# x-agent-kit + OpenAI (API, Agents SDK, ChatGPT)

> Replace `/ABSOLUTE/PATH` with where you cloned the repo (`git clone https://github.com/karthikrshet/x-agent-kit`). No build is needed: `server/x-agent-kit-mcp.mjs` is a self-contained bundle (Node 18+). Remove `X_DRY_RUN` when you're ready to post for real.

### Function calling via the bridge

```bash
export OPENAI_API_KEY=... X_DRY_RUN=true
python integrations/llm_bridge.py --provider openai --model <model-id> "Plan a week of posts for this repo"
```

### OpenAI Agents SDK

```python
import asyncio
from agents import Agent, Runner
from agents.mcp import MCPServerStdio

async def main():
    async with MCPServerStdio(params={"command": "node", "args": ["/ABSOLUTE/PATH/x-agent-kit/server/x-agent-kit-mcp.mjs"], "env": {"X_DRY_RUN": "true"}}) as x:
        agent = Agent(name="X growth", instructions="Preview before posting.", mcp_servers=[x])
        result = await Runner.run(agent, "Draft and preview a launch thread for x-agent-kit")
        print(result.final_output)

asyncio.run(main())
```

### ChatGPT

ChatGPT connectors need a *remote* MCP server (HTTP). This repo ships a stdio server. Use the API or Agents SDK above, or wrap it with an stdio→HTTP MCP proxy.
