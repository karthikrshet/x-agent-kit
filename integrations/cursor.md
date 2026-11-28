# x-agent-kit + Cursor

> Replace `/ABSOLUTE/PATH` with where you cloned the repo (`git clone https://github.com/karthikrshet/x-agent-kit`). No build is needed: `server/x-agent-kit-mcp.mjs` is a self-contained bundle (Node 18+). Remove `X_DRY_RUN` when you're ready to post for real.

Add to `~/.cursor/mcp.json` (global) or `.cursor/mcp.json` (per project):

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

Open Cursor Settings → MCP and confirm `x-agent-kit` is green. In Agent mode, ask: *"Write a launch thread from README.md and preview it with x_preview_thread."*

`AGENTS.md` in this repo gives Cursor's agent the project conventions automatically.
