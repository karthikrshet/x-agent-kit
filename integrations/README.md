# Integrations

x-agent-kit works with any AI tool, through three layers:

1. **MCP server** (`server/x-agent-kit-mcp.mjs`): the universal standard, supported natively by most AI apps and coding agents.
2. **Function-calling schemas** (`tools.openai.json`, `tools.anthropic.json`) plus **`llm_bridge.py`**: for any model API with tool calling.
3. **Growth know-how for any model:** 7 MCP prompts (`x_viral_post`, `x_thread`, `x_premium_long_post`, `x_rewrite`, `x_repurpose_linkedin`, `x_reply`, `x_system_prompt`), the skills as MCP resources, and [`prompts/x-growth-system-prompt.md`](../prompts/x-growth-system-prompt.md) for chat apps without MCP (ChatGPT, Gemini Gems, Kimi web). Set `X_ACCOUNT_TIER=premium` for 25,000-character posts.

| Tool / model | How | Guide |
|---|---|---|
| Claude Code | Plugin (skills + agents + commands + MCP) | [claude-code.md](claude-code.md) |
| Claude Desktop / claude.ai | MCP + Skills upload | [claude-desktop.md](claude-desktop.md) |
| Cursor | MCP + AGENTS.md | [cursor.md](cursor.md) |
| Windsurf | MCP | [windsurf.md](windsurf.md) |
| VS Code + GitHub Copilot | MCP (agent mode) | [vscode-copilot.md](vscode-copilot.md) |
| Cline / Roo Code | MCP | [cline.md](cline.md) |
| OpenAI Codex CLI | MCP + AGENTS.md | [codex-cli.md](codex-cli.md) |
| Gemini CLI / Gemini API | MCP / bridge | [gemini-cli.md](gemini-cli.md) |
| **Kimi (Moonshot)** API / CLI | Bridge / MCP | [kimi.md](kimi.md) |
| OpenAI API / Agents SDK | Bridge / MCP | [openai-chatgpt.md](openai-chatgpt.md) |
| DeepSeek, Groq, Mistral, OpenRouter, Together | Bridge | [deepseek-groq-mistral-openrouter.md](deepseek-groq-mistral-openrouter.md) |
| Ollama / LM Studio (local) | Bridge / MCP | [ollama-lmstudio.md](ollama-lmstudio.md) |
| Goose, Continue, Zed | MCP | [goose-continue-zed.md](goose-continue-zed.md) |
| LangChain, LangGraph, LlamaIndex | MCP adapters | [langchain-llamaindex.md](langchain-llamaindex.md) |

Missing your tool? If it speaks MCP or OpenAI-style tool calling, it already works. Open a PR with a guide.
