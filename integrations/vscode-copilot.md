# x-agent-kit + VS Code (GitHub Copilot agent mode)

> Replace `/ABSOLUTE/PATH` with where you cloned the repo (`git clone https://github.com/karthikrshet/x-agent-kit`). No build is needed: `server/x-agent-kit-mcp.mjs` is a self-contained bundle (Node 18+). Remove `X_DRY_RUN` when you're ready to post for real.

Create `.vscode/mcp.json`. VS Code prompts for the secrets once and stores them securely:

```json
{
  "inputs": [
    { "type": "promptString", "id": "x-api-key", "description": "X API key", "password": true },
    { "type": "promptString", "id": "x-api-secret", "description": "X API secret", "password": true },
    { "type": "promptString", "id": "x-access-token", "description": "X access token", "password": true },
    { "type": "promptString", "id": "x-access-secret", "description": "X access token secret", "password": true }
  ],
  "servers": {
    "x-agent-kit": {
      "type": "stdio",
      "command": "node",
      "args": ["/ABSOLUTE/PATH/x-agent-kit/server/x-agent-kit-mcp.mjs"],
      "env": {
        "X_API_KEY": "${input:x-api-key}",
        "X_API_SECRET": "${input:x-api-secret}",
        "X_ACCESS_TOKEN": "${input:x-access-token}",
        "X_ACCESS_SECRET": "${input:x-access-secret}",
        "X_DRY_RUN": "true"
      }
    }
  }
}
```

Open Copilot Chat → Agent mode → tools icon, and enable the `x_*` tools.
