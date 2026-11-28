// Exports the MCP server's tools as JSON schemas for any LLM with function calling
// (OpenAI, Kimi, DeepSeek, Gemini, Groq, Mistral, Ollama, Anthropic).
// Usage: npm run export-tools
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";
import { writeFileSync } from "node:fs";

const transport = new StdioClientTransport({
  command: "node",
  args: ["server/x-agent-kit-mcp.mjs"],
  env: { ...process.env, X_DRY_RUN: "true" },
  stderr: "ignore",
});
const client = new Client({ name: "export-tools", version: "1.0.0" });
await client.connect(transport);
const { tools } = await client.listTools();
await client.close();

const clean = (schema) => {
  const { $schema, ...rest } = schema ?? { type: "object", properties: {} };
  return rest;
};

const desc = (t) => (t.description ?? "").replace(/ \(DRY RUN[^)]*\)/, "");

const openai = tools.map((t) => ({
  type: "function",
  function: { name: t.name, description: desc(t), parameters: clean(t.inputSchema) },
}));
const anthropic = tools.map((t) => ({ name: t.name, description: desc(t), input_schema: clean(t.inputSchema) }));

writeFileSync("integrations/tools.openai.json", JSON.stringify(openai, null, 2) + "\n");
writeFileSync("integrations/tools.anthropic.json", JSON.stringify(anthropic, null, 2) + "\n");
console.log(`Exported ${tools.length} tools to integrations/tools.{openai,anthropic}.json`);
