# x-agent-kit + Claude Code

> Replace `/ABSOLUTE/PATH` with where you cloned the repo (`git clone https://github.com/karthikrshet/x-agent-kit`). No build is needed: `server/x-agent-kit-mcp.mjs` is a self-contained bundle (Node 18+). Remove `X_DRY_RUN` when you're ready to post for real.

Easiest: install the **plugin**, which brings all skills, agents, slash commands and the MCP server:

```
/plugin marketplace add karthikrshet/x-agent-kit
/plugin install x-agent-kit@x-agent-kit
```

Claude Code prompts for your X keys (stored in your system keychain). Dry run is on by default.

Then try `/x-agent-kit:thread README.md`, `/x-agent-kit:announce`, `/x-agent-kit:plan-week` or `/x-agent-kit:launch`.

**MCP server only:**

```bash
claude mcp add x-agent-kit \
  -e X_API_KEY=... -e X_API_SECRET=... -e X_ACCESS_TOKEN=... -e X_ACCESS_SECRET=... -e X_DRY_RUN=true \
  -- node /ABSOLUTE/PATH/x-agent-kit/server/x-agent-kit-mcp.mjs
```
