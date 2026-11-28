#!/usr/bin/env node
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { z } from "zod";
import { XClient, ThreadError, configFromEnv } from "./client.js";
import { splitThread, weightedLength } from "./text.js";
import { addToQueue, loadQueue } from "./queue.js";
import { formatReleasePost } from "./release.js";
import { formatPost } from "./format.js";
import { PLAYBOOK, PROMPTS, renderPrompt } from "./playbook.js";
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { join } from "node:path";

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
      if (e instanceof ThreadError) {
        // Keep what was posted visible, and hand back the rest to paste by hand.
        return { content: [{ type: "text", text: JSON.stringify({ error: e.message, posted: e.posted, paste_manually: e.remaining }, null, 2) }], isError: true };
      }
      return fail(e);
    }
  };

const dryNote = client.dryRun ? " (DRY RUN: nothing is actually posted)" : "";

server.registerTool(
  "x_format_post",
  {
    description:
      "Shape text into a ready-to-post X format for the account tier (basic: 280 per post, threads; premium: long posts up to 25,000) and check it against what X's ranking rewards (hook, question, link placement, hashtags, bait, skimmability). Does not post.",
    inputSchema: {
      text: z.string(),
      tier: z.enum(["basic", "premium"]).optional().describe("Defaults to X_ACCOUNT_TIER (basic)"),
      format: z.enum(["auto", "single", "thread", "long"]).optional(),
    },
  },
  safe(({ text, tier, format }: { text: string; tier?: "basic" | "premium"; format?: "auto" | "single" | "thread" | "long" }) =>
    formatPost(text, tier ?? client.tier, format ?? "auto"),
  ),
);

// Prompts: the growth playbook for ANY model in ANY MCP client (Cursor, Kimi, Gemini CLI, Copilot, Claude…).
for (const def of PROMPTS) {
  const argsSchema = Object.fromEntries(
    Object.entries(def.args).map(([k, v]) => [k, v.required ? z.string().describe(v.description) : z.string().optional().describe(v.description)]),
  );
  server.registerPrompt(def.name, { title: def.title, description: def.description, argsSchema }, (args: Record<string, string | undefined>) => ({
    messages: [{ role: "user" as const, content: { type: "text" as const, text: renderPrompt(def, args) } }],
  }));
}
server.registerPrompt(
  "x_system_prompt",
  { title: "X growth system prompt", description: "The full playbook as a system prompt for any model: hooks, algorithm signals, basic vs Premium formats, post package output." },
  () => ({ messages: [{ role: "user" as const, content: { type: "text" as const, text: PLAYBOOK } }] }),
);

// Resources: the playbook and every skill, readable by any MCP client.
server.registerResource(
  "playbook",
  "x-agent-kit://playbook",
  { title: "X growth playbook", description: "How to write posts X's ranking rewards, for basic and Premium accounts", mimeType: "text/markdown" },
  async (uri: URL) => ({ contents: [{ uri: uri.href, mimeType: "text/markdown", text: PLAYBOOK }] }),
);
const skillsDir = fileURLToPath(new URL("../skills", import.meta.url));
if (existsSync(skillsDir)) {
  for (const name of readdirSync(skillsDir)) {
    const file = join(skillsDir, name, "SKILL.md");
    if (!existsSync(file)) continue;
    const desc = /description:\s*(.+)/.exec(readFileSync(file, "utf8"))?.[1]?.trim() ?? name;
    server.registerResource(
      `skill-${name}`,
      `x-agent-kit://skills/${name}`,
      { title: name, description: desc, mimeType: "text/markdown" },
      async (uri: URL) => ({ contents: [{ uri: uri.href, mimeType: "text/markdown", text: readFileSync(file, "utf8") }] }),
    );
  }
}

server.registerTool(
  "x_whoami",
  { description: "Return the authenticated X account." + dryNote, inputSchema: {} },
  safe(async () => client.me()),
);

server.registerTool(
  "x_count",
  {
    description: "Count a draft's weighted length the way X does (URLs=23, emoji=2) against the account tier's limit (basic 280, premium 25,000).",
    inputSchema: { text: z.string() },
  },
  safe(({ text }: { text: string }) => {
    const len = weightedLength(text);
    return { weightedLength: len, max: client.maxLength, tier: client.tier, fits: len <= client.maxLength };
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
    description:
      "Publish a single post to X. Only call after the user approved the exact text. Note: X only allows API replies (reply_to) to posts whose author mentioned or quoted you; for anyone else, give the user a draft to paste." +
      dryNote,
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
console.error(`x-agent-kit MCP server running (${client.tier} tier)${client.dryRun ? " in DRY RUN mode" : ""}`);
