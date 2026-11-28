# x-agent-kit + Claude Desktop & claude.ai

> Replace `/ABSOLUTE/PATH` with where you cloned the repo (`git clone https://github.com/karthikrshet/x-agent-kit`). No build is needed: `server/x-agent-kit-mcp.mjs` is a self-contained bundle (Node 18+). Remove `X_DRY_RUN` when you're ready to post for real.

Edit `claude_desktop_config.json` (Settings → Developer → Edit Config):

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

Restart Claude Desktop. The 12 `x_*` tools appear under the tools menu.

**Skills:** zip any folder in `skills/` (e.g. `skills/x-viral-hooks`) and upload it under Settings → Capabilities → Skills, in the desktop app or on claude.ai.
