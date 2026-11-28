#!/usr/bin/env node
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { z } from "zod";
import { XClient, configFromEnv } from "./client.js";
import { splitThread, weightedLength } from "./text.js";
import { addToQueue, loadQueue } from "./queue.js";
import { formatReleasePost } from "./release.js";

// Validate without zod's JIT, which builds functions at runtime (safer, CSP-friendly).
z.config({ jitless: true });

const client = new XClient(configFromEnv());
const QUEUE = process.env.X_QUEUE_FILE ?? "x-queue.yaml";

const server = new McpServer({ name: "x-agent-kit", version: "0.3.0" });

type ToolResult = { content: { type: "text"; text: string }[]; isError?: boolean };
const ok = (data: unknown): ToolResult => ({
  content: [{ type: "text", text: typeof data === "string" ? data : JSON.stringify(data, null, 2) }],
});
const fail = (err: unknown): ToolResult => ({
  content: [{ type: "text", text: `Error: ${err instanceof Error ? err.message : String(err)}` }],
  isError: true,
});
const safe =
  <A>(fn: (args: A) => Promise<unknown> | unknown) =>
  async (args: A): Promise<ToolResult> => {
    try {
      return ok(await fn(args));
    } catch (e) {
      return fail(e);
    }
  };

const dryNote = client.dryRun ? " (DRY RUN: nothing is actually posted)" : "";

server.registerTool(
  "x_whoami",
  { description: "Return the authenticated X account." + dryNote, inputSchema: {} },
  safe(async () => client.me()),
);

server.registerTool(
  "x_count",
  {
    description: "Count a draft's weighted length the way X does (URLs=23, emoji=2). Use before posting.",
    inputSchema: { text: z.string() },
  },
  safe(({ text }: { text: string }) => {
    const len = weightedLength(text);
    return { weightedLength: len, max: client.maxLength, fits: len <= client.maxLength };
  }),
);

server.registerTool(
  "x_preview_thread",
  {
    description:
      "Split long text into thread posts WITHOUT posting. Use '---' on its own line to force a break. Always show this preview to the user before x_post_thread.",
    inputSchema: { text: z.string(), numbering: z.boolean().optional() },
  },
  safe(({ text, numbering }: { text: string; numbering?: boolean }) => {
    const posts = splitThread(text, { maxLength: client.maxLength, numbering });
    return posts.map((p, i) => ({ n: i + 1, length: weightedLength(p), text: p }));
  }),
);

server.registerTool(
  "x_post",
  {
    description: "Publish a single post to X. Only call after the user approved the exact text." + dryNote,
    inputSchema: {
      text: z.string(),
      reply_to: z.string().optional().describe("Post ID to reply to"),
      quote: z.string().optional().describe("Post ID to quote"),
    },
  },
  safe(({ text, reply_to, quote }: { text: string; reply_to?: string; quote?: string }) =>
    client.post(text, { replyTo: reply_to, quote }),
  ),
);

server.registerTool(
  "x_post_thread",
  {
    description:
      "Publish a thread. Pass either `posts` (already split) or `text` (auto-split). Only after user approval." + dryNote,
    inputSchema: {
      posts: z.array(z.string()).optional(),
      text: z.string().optional(),
      numbering: z.boolean().optional(),
      reply_to: z.string().optional(),
    },
  },
  safe(
    async ({ posts, text, numbering, reply_to }: { posts?: string[]; text?: string; numbering?: boolean; reply_to?: string }) => {
      const list = posts?.length ? posts : text ? splitThread(text, { maxLength: client.maxLength, numbering }) : [];
      if (!list.length) throw new Error("Provide `posts` or `text`.");
      return client.thread(list, { replyTo: reply_to });
    },
  ),
);

server.registerTool(
  "x_delete",
  { description: "Delete one of your posts by ID." + dryNote, inputSchema: { id: z.string() } },
  safe(async ({ id }: { id: string }) => ({ deleted: await client.delete(id) })),
);

server.registerTool(
  "x_search_recent",
  {
    description: "Search posts from the last 7 days (X API search syntax, e.g. '\"my-repo\" -is:retweet').",
    inputSchema: { query: z.string(), max: z.number().int().min(1).max(100).optional() },
  },
  safe(({ query, max }: { query: string; max?: number }) => client.searchRecent(query, max ?? 10)),
);

server.registerTool(
  "x_mentions",
  {
    description: "Fetch recent mentions of the authenticated account (for drafting replies; never auto-reply).",
    inputSchema: { max: z.number().int().min(1).max(100).optional() },
  },
  safe(({ max }: { max?: number }) => client.mentions(max ?? 20)),
);

server.registerTool(
  "x_metrics",
  {
    description: "Get public metrics (likes, reposts, replies, impressions where available) for post IDs.",
    inputSchema: { ids: z.array(z.string()).min(1).max(100) },
  },
  safe(({ ids }: { ids: string[] }) => client.metrics(ids)),
);

server.registerTool(
  "x_queue_add",
  {
    description: `Schedule a post in the git-friendly queue file (${QUEUE}). The GitHub Action publishes due items.`,
    inputSchema: {
      text: z.string(),
      at: z.string().describe("ISO 8601 time with offset, e.g. 2026-12-01T09:30:00+05:30"),
      thread: z.boolean().optional(),
      id: z.string().optional(),
      also: z.array(z.enum(["bluesky", "linkedin"])).optional().describe("Also cross-post to these networks"),
    },
  },
  safe(({ text, at, thread, id, also }: { text: string; at: string; thread?: boolean; id?: string; also?: string[] }) =>
    addToQueue(QUEUE, { text, at, thread, id, also }),
  ),
);

server.registerTool(
  "x_queue_list",
  { description: `List scheduled posts in ${QUEUE}.`, inputSchema: {} },
  safe(() => loadQueue(QUEUE).posts),
);

server.registerTool(
  "x_release_post",
  {
    description: "Draft an announcement post from GitHub release notes (does not post).",
    inputSchema: {
      repo: z.string().describe("owner/name"),
      tag: z.string(),
      url: z.string(),
      name: z.string().optional(),
      notes: z.string().optional().describe("Release notes markdown"),
      template: z.string().optional(),
    },
  },
  safe((a: { repo: string; tag: string; url: string; name?: string; notes?: string; template?: string }) =>
    formatReleasePost({ repo: a.repo, tag: a.tag, url: a.url, name: a.name, body: a.notes }, a.template, client.maxLength),
  ),
);

await server.connect(new StdioServerTransport());
console.error(`x-agent-kit MCP server running${client.dryRun ? " in DRY RUN mode" : ""}`);
