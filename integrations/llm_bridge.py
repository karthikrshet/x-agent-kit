"""Universal bridge: let ANY OpenAI-compatible model use x-agent-kit's tools.

Works with Kimi (Moonshot), OpenAI, DeepSeek, Gemini, Groq, Mistral,
OpenRouter, Together, and local models in Ollama or LM Studio, as long as the
model supports tool/function calling.

The model sees the 12 x-agent-kit tools; tool calls run against the real MCP
server. Posting tools ask for confirmation in the terminal before they run.

  pip install openai mcp
  export X_DRY_RUN=true            # recommended while testing
  export MOONSHOT_API_KEY=...
  python integrations/llm_bridge.py --provider kimi --model <kimi-model-id> \
      "Draft a launch thread for this repo and preview it"
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from pathlib import Path

PROVIDERS = {
    "openai": ("https://api.openai.com/v1", "OPENAI_API_KEY"),
    "kimi": ("https://api.moonshot.ai/v1", "MOONSHOT_API_KEY"),
    "deepseek": ("https://api.deepseek.com", "DEEPSEEK_API_KEY"),
    "gemini": ("https://generativelanguage.googleapis.com/v1beta/openai/", "GEMINI_API_KEY"),
    "groq": ("https://api.groq.com/openai/v1", "GROQ_API_KEY"),
    "mistral": ("https://api.mistral.ai/v1", "MISTRAL_API_KEY"),
    "openrouter": ("https://openrouter.ai/api/v1", "OPENROUTER_API_KEY"),
    "together": ("https://api.together.xyz/v1", "TOGETHER_API_KEY"),
    "ollama": ("http://localhost:11434/v1", ""),
    "lmstudio": ("http://localhost:1234/v1", ""),
}
WRITE_TOOLS = {"x_post", "x_post_thread", "x_delete"}
SERVER = Path(__file__).resolve().parent.parent / "server" / "x-agent-kit-mcp.mjs"
SYSTEM = (
    "You help an open-source maintainer grow on X using the x_* tools. "
    "Always preview drafts (x_preview_thread / x_count) and show them to the user before posting. "
    "Never invent metrics. Keep posts specific and honest."
)


def to_openai_tools(mcp_tools) -> list[dict]:
    out = []
    for t in mcp_tools:
        raw = getattr(t, "input_schema", None) or getattr(t, "inputSchema", None)
        schema = dict(raw or {"type": "object", "properties": {}})
        schema.pop("$schema", None)
        out.append({"type": "function", "function": {"name": t.name, "description": t.description or "", "parameters": schema}})
    return out


def confirm(name: str, args: dict) -> bool:
    if name not in WRITE_TOOLS or os.environ.get("X_DRY_RUN", "").lower() in {"1", "true", "yes"}:
        return True
    print(f"\n⚠ The model wants to call {name} with:\n{json.dumps(args, indent=2, ensure_ascii=False)}")
    return input("Allow? [y/N] ").strip().lower() == "y"


async def run(provider: str, model: str, prompt: str, base_url: str | None, max_turns: int, tier: str = "basic") -> None:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    from openai import OpenAI

    url, key_env = PROVIDERS.get(provider, (base_url, "OPENAI_API_KEY"))
    llm = OpenAI(base_url=base_url or url, api_key=(os.environ.get(key_env) if key_env else None) or "not-needed")
    params = StdioServerParameters(command="node", args=[str(SERVER)], env={**os.environ, "X_ACCOUNT_TIER": tier})

    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = to_openai_tools((await session.list_tools()).tools)
            # Give the model the full growth playbook (hooks, ranking signals, basic vs Premium formats).
            try:
                playbook = (await session.get_prompt("x_system_prompt")).messages[0].content.text
            except Exception:
                playbook = ""
            system = f"{SYSTEM}\nAccount tier: {tier.upper()}.\n\n{playbook}"
            messages: list[dict] = [{"role": "system", "content": system}, {"role": "user", "content": prompt}]

            for _ in range(max_turns):
                resp = llm.chat.completions.create(model=model, messages=messages, tools=tools)
                msg = resp.choices[0].message
                messages.append(msg.model_dump(exclude_none=True))
                if not msg.tool_calls:
                    print(msg.content)
                    return
                for call in msg.tool_calls:
                    args = json.loads(call.function.arguments or "{}")
                    if confirm(call.function.name, args):
                        result = await session.call_tool(call.function.name, args)
                        text = "\n".join(getattr(c, "text", "") for c in result.content)
                    else:
                        text = "User declined this action."
                    print(f"→ {call.function.name}: {text[:200]}", file=sys.stderr)
                    messages.append({"role": "tool", "tool_call_id": call.id, "content": text})
            print("Stopped after max turns.", file=sys.stderr)


def main() -> None:
    p = argparse.ArgumentParser(description="Use x-agent-kit tools from any OpenAI-compatible model.")
    p.add_argument("prompt")
    p.add_argument("--provider", default="openai", help=", ".join(PROVIDERS) + " (or use --base-url)")
    p.add_argument("--model", required=True)
    p.add_argument("--base-url")
    p.add_argument("--max-turns", type=int, default=8)
    p.add_argument("--tier", choices=["basic", "premium"], default=os.environ.get("X_ACCOUNT_TIER", "basic"))
    a = p.parse_args()
    asyncio.run(run(a.provider, a.model, a.prompt, a.base_url, a.max_turns, a.tier))


if __name__ == "__main__":
    main()
