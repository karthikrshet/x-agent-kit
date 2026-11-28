# x-agent-kit + LangChain, LangGraph & LlamaIndex

> Replace `/ABSOLUTE/PATH` with where you cloned the repo (`git clone https://github.com/karthikrshet/x-agent-kit`). No build is needed: `server/x-agent-kit-mcp.mjs` is a self-contained bundle (Node 18+). Remove `X_DRY_RUN` when you're ready to post for real.

### LangChain / LangGraph

```python
from langchain_mcp_adapters.client import MultiServerMCPClient

client = MultiServerMCPClient({
    "x": {"command": "node", "args": ["/ABSOLUTE/PATH/x-agent-kit/server/x-agent-kit-mcp.mjs"], "transport": "stdio", "env": {"X_DRY_RUN": "true"}}
})
tools = await client.get_tools()   # 12 LangChain tools, ready for any agent
```

### LlamaIndex

```python
from llama_index.tools.mcp import BasicMCPClient, McpToolSpec

client = BasicMCPClient("node", args=["/ABSOLUTE/PATH/x-agent-kit/server/x-agent-kit-mcp.mjs"], env={"X_DRY_RUN": "true"})
tools = await McpToolSpec(client=client).to_tool_list_async()
```

### Anything else

`tools.openai.json` and `tools.anthropic.json` contain JSON schemas for all 12 tools. Regenerate them with `npm run export-tools`.
