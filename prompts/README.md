# Use the growth playbook with any AI

`x-growth-system-prompt.md` is the same playbook the MCP server serves: hooks, X's published ranking signals, basic (280) vs Premium (25,000) formats, and a ready-to-paste "post package" output.

| Where | How |
|---|---|
| **Any MCP client** (Claude, Cursor, VS Code, Codex, Gemini CLI, Kimi CLI, Windsurf, Cline, Zed…) | Connect the MCP server and pick a prompt: `x_viral_post`, `x_thread`, `x_premium_long_post`, `x_rewrite`, `x_repurpose_linkedin`, `x_reply`, `x_system_prompt` |
| **ChatGPT** | Settings → Personalization → Custom instructions, or a custom GPT's instructions: paste the file |
| **Gemini** | Create a Gem and paste the file as its instructions |
| **Kimi / DeepSeek / Qwen / any chat app** | Paste the file as the first message, then ask: "Write a Premium post about …" |
| **APIs** (OpenAI-compatible, Anthropic) | Send the file as the `system` message |
| **Local models** (Ollama, LM Studio) | Use it as the system prompt; see `integrations/ollama-lmstudio.md` |

Then ask for what you need:

- "Write a basic-account post about our v1.2 release: dark mode, JSON export."
- "Turn this README into a Premium long post for backend developers."
- "Rewrite this draft for more replies: …"

Regenerate after editing `src/playbook.ts`: `npm run bundle && npm run export-tools`.
