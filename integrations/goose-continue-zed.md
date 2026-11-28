# x-agent-kit + Goose, Continue, Zed

> Replace `/ABSOLUTE/PATH` with where you cloned the repo (`git clone https://github.com/karthikrshet/x-agent-kit`). No build is needed: `server/x-agent-kit-mcp.mjs` is a self-contained bundle (Node 18+). Remove `X_DRY_RUN` when you're ready to post for real.

### Goose

`~/.config/goose/config.yaml`:

```yaml
extensions:
  x-agent-kit:
    type: stdio
    cmd: node
    args: ["/ABSOLUTE/PATH/x-agent-kit/server/x-agent-kit-mcp.mjs"]
    envs: { X_DRY_RUN: "true" }
    enabled: true
```

### Continue

`~/.continue/config.yaml`:

```yaml
mcpServers:
  - name: x-agent-kit
    command: node
    args: ["/ABSOLUTE/PATH/x-agent-kit/server/x-agent-kit-mcp.mjs"]
    env:
      X_DRY_RUN: "true"
```

### Zed

In `settings.json`, add an entry under `context_servers` (check Zed's docs for your version's exact shape):

```json
{
  "context_servers": {
    "x-agent-kit": {
      "command": "node",
      "args": ["/ABSOLUTE/PATH/x-agent-kit/server/x-agent-kit-mcp.mjs"],
      "env": { "X_DRY_RUN": "true" }
    }
  }
}
```
