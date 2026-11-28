# x-agent-kit + Google Gemini CLI

> Replace `/ABSOLUTE/PATH` with where you cloned the repo (`git clone https://github.com/karthikrshet/x-agent-kit`). No build is needed: `server/x-agent-kit-mcp.mjs` is a self-contained bundle (Node 18+). Remove `X_DRY_RUN` when you're ready to post for real.

```bash
gemini mcp add x-agent-kit node /ABSOLUTE/PATH/x-agent-kit/server/x-agent-kit-mcp.mjs
```

Or add to `~/.gemini/settings.json`:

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

Run `/mcp` inside Gemini CLI to confirm the tools loaded.

**Gemini API (function calling):** use `integrations/llm_bridge.py --provider gemini --model <gemini-model>` with `GEMINI_API_KEY` set.
