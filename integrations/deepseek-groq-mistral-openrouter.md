# x-agent-kit + DeepSeek, Groq, Mistral, OpenRouter, Together

> Replace `/ABSOLUTE/PATH` with where you cloned the repo (`git clone https://github.com/karthikrshet/x-agent-kit`). No build is needed: `server/x-agent-kit-mcp.mjs` is a self-contained bundle (Node 18+). Remove `X_DRY_RUN` when you're ready to post for real.

All of these expose OpenAI-compatible APIs with tool calling, so they work through the same bridge:

| Provider | `--provider` | API key env var |
|---|---|---|
| DeepSeek | `deepseek` | `DEEPSEEK_API_KEY` |
| Groq | `groq` | `GROQ_API_KEY` |
| Mistral | `mistral` | `MISTRAL_API_KEY` |
| OpenRouter (hundreds of models) | `openrouter` | `OPENROUTER_API_KEY` |
| Together | `together` | `TOGETHER_API_KEY` |
| Any other OpenAI-compatible API | anything + `--base-url` | `OPENAI_API_KEY` |

```bash
python integrations/llm_bridge.py --provider openrouter --model <vendor/model> "Score my last 5 posts and suggest improvements"
x-draft CHANGELOG.md --provider deepseek --model <model-id>
```

Pick a model that supports tool/function calling for the bridge. Any chat model works for `x-draft`.
