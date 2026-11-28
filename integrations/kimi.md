# x-agent-kit + Kimi (Moonshot AI)

> Replace `/ABSOLUTE/PATH` with where you cloned the repo (`git clone https://github.com/karthikrshet/x-agent-kit`). No build is needed: `server/x-agent-kit-mcp.mjs` is a self-contained bundle (Node 18+). Remove `X_DRY_RUN` when you're ready to post for real.

### Kimi API: tool calling through the bridge

Kimi's API is OpenAI-compatible and supports tool calling, so the universal bridge works out of the box:

```bash
pip install openai mcp
export MOONSHOT_API_KEY=...        # platform.moonshot.ai
export X_DRY_RUN=true
python integrations/llm_bridge.py --provider kimi --model <kimi-model-id> \
  "Read my README, draft a 5-post launch thread and preview it"
```

The `kimi` preset targets `https://api.moonshot.ai/v1`. For the mainland China endpoint, pass `--base-url https://api.moonshot.cn/v1`.

### Kimi for drafting only

```bash
pip install "x-agent-kit[agent]"
x-draft README.md --provider kimi --model <kimi-model-id> --out thread.md
```

### Kimi CLI / Kimi Code (MCP)

Kimi's coding CLI accepts standard MCP server configs. Use this server entry (see `kimi --help` for where your version reads MCP config from):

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

### Raw function calling

Pass `integrations/tools.openai.json` as `tools` in any Kimi chat-completions request, and execute the calls with the MCP server (see `llm_bridge.py`).
