# x-agent-kit + OpenAI Codex CLI

> Replace `/ABSOLUTE/PATH` with where you cloned the repo (`git clone https://github.com/karthikrshet/x-agent-kit`). No build is needed: `server/x-agent-kit-mcp.mjs` is a self-contained bundle (Node 18+). Remove `X_DRY_RUN` when you're ready to post for real.

```bash
codex mcp add x-agent-kit --env X_DRY_RUN=true -- node /ABSOLUTE/PATH/x-agent-kit/server/x-agent-kit-mcp.mjs
```

Or edit `~/.codex/config.toml`:

```toml
[mcp_servers.x-agent-kit]
command = "node"
args = ["/ABSOLUTE/PATH/x-agent-kit/server/x-agent-kit-mcp.mjs"]

[mcp_servers.x-agent-kit.env]
X_API_KEY = "..."
X_API_SECRET = "..."
X_ACCESS_TOKEN = "..."
X_ACCESS_SECRET = "..."
X_DRY_RUN = "true"
```

Codex reads `AGENTS.md` in this repo for conventions.
