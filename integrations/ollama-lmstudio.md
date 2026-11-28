# x-agent-kit + Local models: Ollama & LM Studio

> Replace `/ABSOLUTE/PATH` with where you cloned the repo (`git clone https://github.com/karthikrshet/x-agent-kit`). No build is needed: `server/x-agent-kit-mcp.mjs` is a self-contained bundle (Node 18+). Remove `X_DRY_RUN` when you're ready to post for real.

Run everything on your own machine. Nothing leaves it except the posts you approve.

### Ollama

```bash
ollama pull <tool-capable-model>      # e.g. a recent Llama, Qwen or Mistral build with tool support
python integrations/llm_bridge.py --provider ollama --model <model> "Draft a thread about my repo"
x-draft README.md --provider ollama --model <model>
```

### LM Studio

Start the local server (Developer tab), then use `--provider lmstudio`. LM Studio can also load MCP servers directly: add the server to its `mcp.json`:

```json
{
  "mcpServers": {
    "x-agent-kit": {
      "command": "node",
      "args": ["/ABSOLUTE/PATH/x-agent-kit/server/x-agent-kit-mcp.mjs"],
      "env": {
        "X_API_KEY": "...",
        "X_API_SECRET": "...",
        "X_ACCESS_TOKEN": "...",
        "X_ACCESS_SECRET": "...",
        "X_DRY_RUN": "true"
      }
    }
  }
}
```
