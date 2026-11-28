"""x-draft: a Claude-powered thread drafting agent with the validator in the loop.

It reads a source (README, blog post, changelog), drafts a thread, validates
every post, sends any errors and warnings back to Claude, and repeats until the
thread passes or it runs out of attempts. It never posts; review the output and
publish with the x-agent-kit CLI, MCP server or queue.

  pip install "x-agent-kit[agent]"
  export ANTHROPIC_API_KEY=...
  x-draft README.md --goal "launch thread for the v1 release" --out thread.md
"""

from __future__ import annotations

import argparse
import os
import sys

from .validator import validate_thread

SYSTEM = """You write X (Twitter) threads for open-source developers.
Rules:
- 4-8 posts. One idea per post. Concrete: commands, numbers, before/after.
- Post 1 is a hook stating the outcome. No "A thread 🧵" and no hype words (game-changer, revolutionize, unlock, dive in).
- Put the main link in the LAST post, never the first.
- At most 2 hashtags in the whole thread, at most 1 emoji per post.
- Never invent metrics, users or quotes. Use only facts from the source.
- Each post must be at most {limit} weighted characters (URLs count as 23, emoji as 2).
Output ONLY the thread: posts separated by a line containing exactly ---, no numbering, no commentary."""


def draft(source: str, goal: str, model: str, max_length: int = 280, attempts: int = 3, voice: str | None = None) -> tuple[str, list]:
    try:
        import anthropic
    except ImportError as e:  # pragma: no cover
        raise SystemExit('Install the agent extra: pip install "x-agent-kit[agent]"') from e

    client = anthropic.Anthropic()
    limit = max_length - 6  # leave room for " 1/n" numbering
    system = SYSTEM.format(limit=limit) + (f"\nWrite in this voice: {voice}" if voice else "")
    messages: list[dict] = [
        {"role": "user", "content": f"Goal: {goal}\n\n<source>\n{source[:60_000]}\n</source>"},
    ]
    thread, issues = "", []
    for attempt in range(1, attempts + 1):
        resp = client.messages.create(model=model, max_tokens=2000, system=system, messages=messages)
        thread = "".join(b.text for b in resp.content if getattr(b, "type", "") == "text").strip()
        issues = validate_thread(thread, max_length)
        blocking = [i for i in issues if i.level == "error" or i.code in {"will-split", "link-first", "hashtags", "spam-phrase"}]
        print(f"attempt {attempt}: {len(issues)} issue(s), {len(blocking)} to fix", file=sys.stderr)
        if not blocking:
            break
        feedback = "\n".join(f"- {i.where() or 'thread'}: {i.message}" for i in blocking)
        messages += [
            {"role": "assistant", "content": thread},
            {"role": "user", "content": f"The validator found problems. Fix them and return the full thread again:\n{feedback}"},
        ]
    return thread, issues


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="x-draft", description="Draft a validated X thread from a source file with Claude.")
    p.add_argument("source", help="File to draft from, or '-' for stdin")
    p.add_argument("--goal", default="an engaging thread that makes developers want to try this project")
    p.add_argument("--voice", help="Short description of the author's voice")
    p.add_argument("--model", default=os.environ.get("X_AGENT_MODEL", "claude-sonnet-5-5"))
    p.add_argument("--max-length", type=int, default=280)
    p.add_argument("--attempts", type=int, default=3)
    p.add_argument("--out", help="Write the thread to this file")
    args = p.parse_args(argv)

    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("Set ANTHROPIC_API_KEY first.", file=sys.stderr)
        return 2
    source = sys.stdin.read() if args.source == "-" else open(args.source, encoding="utf-8").read()
    thread, issues = draft(source, args.goal, args.model, args.max_length, args.attempts, args.voice)

    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(thread + "\n")
        print(f"Wrote {args.out}", file=sys.stderr)
    else:
        print(thread)
    remaining = [i for i in issues if i.level == "error"]
    for i in issues:
        print(f"  {i.level}: {i.where()} {i.message}", file=sys.stderr)
    return 1 if remaining else 0


if __name__ == "__main__":
    sys.exit(main())
