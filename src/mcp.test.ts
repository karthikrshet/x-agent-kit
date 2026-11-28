import { describe, it, expect, beforeAll, afterAll } from "vitest";
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";
import { mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

// End-to-end: spawn the bundled server exactly as MCP clients do.
let client: Client;
const text = (r: any) => r.content[0].text as string;

beforeAll(async () => {
  const queue = join(mkdtempSync(join(tmpdir(), "xmcp-")), "q.yaml");
  const transport = new StdioClientTransport({
    command: "node",
    args: ["server/x-agent-kit-mcp.mjs"],
    env: { ...process.env, X_DRY_RUN: "true", X_QUEUE_FILE: queue } as Record<string, string>,
    stderr: "ignore",
  });
  client = new Client({ name: "test", version: "1.0.0" });
  await client.connect(transport);
});
afterAll(async () => client?.close());

describe("MCP server", () => {
  it("serves the growth playbook as prompts and resources to any MCP client", async () => {
    const { prompts } = await client.listPrompts();
    const names = prompts.map((p) => p.name);
    for (const n of ["x_system_prompt", "x_viral_post", "x_thread", "x_premium_long_post", "x_rewrite", "x_repurpose_linkedin", "x_reply", "x_quote", "x_dm_cta"]) expect(names).toContain(n);
    const p = await client.getPrompt({ name: "x_viral_post", arguments: { topic: "We shipped dark mode", tier: "premium" } });
    const t = (p.messages[0].content as any).text as string;
    expect(t).toContain("PREMIUM");
    expect(t).toContain("+75");
    expect(t).toContain("We shipped dark mode");
    const { resources } = await client.listResources();
    expect(resources.map((r) => r.uri)).toContain("x-agent-kit://skills/x-viral-hooks");
    const r = await client.readResource({ uri: "x-agent-kit://playbook" });
    expect((r.contents[0] as any).text).toContain("Premium accounts");
  });

  it("formats posts for basic and premium tiers", async () => {
    const long = "I cut our CI from 14 minutes to 3. Here's how:\n\n" + "One step after another, explained in detail. ".repeat(20) + "\n\nWhat's your slowest step?";
    const basic = JSON.parse(text(await client.callTool({ name: "x_format_post", arguments: { text: long, tier: "basic" } })));
    expect(basic.format).toBe("thread");
    expect(basic.posts.every((p: any) => p.length <= 280)).toBe(true);
    const premium = JSON.parse(text(await client.callTool({ name: "x_format_post", arguments: { text: long, tier: "premium" } })));
    expect(premium.format).toBe("long");
    expect(premium.posts).toHaveLength(1);
    expect(premium.preview.length).toBeLessThan(300);
  });

  it("lists all 13 tools", async () => {
    const { tools } = await client.listTools();
    expect(tools.map((t) => t.name).sort()).toEqual(
      [
        "x_count", "x_delete", "x_format_post", "x_mentions", "x_metrics", "x_post", "x_post_thread", "x_preview_thread",
        "x_queue_add", "x_queue_list", "x_release_post", "x_search_recent", "x_whoami",
      ].sort(),
    );
  });

  it("previews and posts a thread in dry-run", async () => {
    const preview = JSON.parse(text(await client.callTool({ name: "x_preview_thread", arguments: { text: "a\n---\nb" } })));
    expect(preview).toHaveLength(2);
    const posted = JSON.parse(text(await client.callTool({ name: "x_post_thread", arguments: { posts: ["one", "two"] } })));
    expect(posted[1].url).toContain("dry_run");
  });

  it("rejects over-length posts with isError", async () => {
    const r: any = await client.callTool({ name: "x_post", arguments: { text: "x".repeat(300) } });
    expect(r.isError).toBe(true);
  });

  it("schedules and lists queue items", async () => {
    await client.callTool({ name: "x_queue_add", arguments: { id: "t1", text: "hi", at: "2030-01-01T09:00:00Z" } });
    const list = JSON.parse(text(await client.callTool({ name: "x_queue_list", arguments: {} })));
    expect(list[0].id).toBe("t1");
  });
});
