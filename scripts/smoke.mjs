// Runtime smoke test with no dev dependencies, so it runs on every supported Node (18+).
// Spawns the bundled MCP server like a real client, and runs the bundled CLI.
import { spawn, execFileSync } from "node:child_process";
import assert from "node:assert/strict";

const env = { ...process.env, X_DRY_RUN: "true" };

// CLI
const count = execFileSync("node", ["server/x-agent-kit.mjs", "count", "hello"], { env }).toString();
assert.match(count, /5\/280/);
const thread = execFileSync("node", ["server/x-agent-kit.mjs", "thread", "examples/launch-thread.md"], { env }).toString();
assert.match(thread, /dry-run/);

// MCP over stdio (JSON-RPC, newline-delimited)
const srv = spawn("node", ["server/x-agent-kit-mcp.mjs"], { env, stdio: ["pipe", "pipe", "ignore"] });
const replies = new Map();
let buf = "";
srv.stdout.on("data", (d) => {
  buf += d;
  let i;
  while ((i = buf.indexOf("\n")) >= 0) {
    const line = buf.slice(0, i);
    buf = buf.slice(i + 1);
    if (line.trim()) {
      const msg = JSON.parse(line);
      if (msg.id) replies.set(msg.id, msg);
    }
  }
});
const send = (m) => srv.stdin.write(JSON.stringify({ jsonrpc: "2.0", ...m }) + "\n");
const wait = async (id) => {
  for (let i = 0; i < 100 && !replies.has(id); i++) await new Promise((r) => setTimeout(r, 50));
  assert.ok(replies.has(id), `no reply to request ${id}`);
  return replies.get(id);
};

send({ id: 1, method: "initialize", params: { protocolVersion: "2025-06-18", capabilities: {}, clientInfo: { name: "smoke", version: "1" } } });
await wait(1);
send({ method: "notifications/initialized" });
send({ id: 2, method: "tools/list" });
const tools = (await wait(2)).result.tools;
assert.equal(tools.length, 13);
send({ id: 3, method: "tools/call", params: { name: "x_post_thread", arguments: { posts: ["one", "two"] } } });
const posted = JSON.parse((await wait(3)).result.content[0].text);
assert.equal(posted.length, 2);
srv.kill();
console.log(`smoke ok on Node ${process.versions.node}: CLI + MCP (${tools.length} tools)`);
