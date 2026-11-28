"""Turns a Candidate into a validated post: an LLM when a key is set, templates otherwise.

Every draft goes through the validator and the reach scorer. Errors are sent back to
the model to fix; a draft that still fails, or scores below `min_score`, is dropped.
"""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field

from ..scoring import score_post, score_thread
from ..validator import validate_text, validate_thread, weighted_length
from .config import Config
from .sources import Candidate

SYSTEM = """You write X (Twitter) posts for an open-source project, in the maintainer's own voice.
Voice: {voice}
Rules, from what X's published ranking rewards:
- Lead with the concrete outcome or the most surprising true fact. No "Excited to share", no "A thread 🧵".
- One idea per post. Specific: names, commands, numbers that appear in the material.
- End with a genuine question that invites replies when it fits.
- Put any link in the LAST post of a thread; for a single post, at the very end.
- At most {hashtags} hashtag(s). At most one emoji per post. No hype words (game-changer, revolutionary, insane).
- NEVER invent metrics, users, quotes or features that are not in the material.
- Each post at most {limit} weighted characters (URLs count as 23, emoji as 2).
{tier_rules}
Reply with JSON only: {{"format": "single" | "thread" | "long", "posts": ["...", "..."]}}."""

TIER_RULES = {
    "basic": 'Account: BASIC (280 per post). Use "thread" (3-6 posts) only when the material genuinely needs it; otherwise "single".',
    "premium": 'Account: PREMIUM (one post up to 25,000 characters). For rich material use "long": ONE post of 600-2,000 characters whose first 280 characters hook on their own (the feed cuts there), then short paragraphs separated by blank lines and "•" bullets. Plain text only (no Unicode bold). Use "single" for small updates.',
}

KIND_GOALS = {
    "release": "Announce this release: the 2-3 changes users will notice most.",
    "pr": "Share this newly merged change: what users can now do.",
    "commits": "A short 'shipped recently' update from these changes.",
    "contributors": "Invite new contributors to these good first issues.",
    "inbox": "Turn this note into a native X post.",
    "linkedin": "Repurpose this LinkedIn post for X: shorter, punchier, no corporate tone, keep the insight.",
    "feed": "Share this article: lead with its key insight, link at the end.",
    "evergreen": "Write a useful, standalone post about this topic for the project's audience.",
}


@dataclass
class Draft:
    candidate: Candidate
    posts: list[str]
    score: int
    issues: list = field(default_factory=list)
    writer: str = "template"

    @property
    def thread(self) -> bool:
        return len(self.posts) > 1

    @property
    def text(self) -> str:
        return "\n---\n".join(self.posts)


def _blocking(issues) -> list:
    return [i for i in issues if i.level == "error" or i.code in {"will-split", "spam-phrase"}]


def _check(posts: list[str], max_length: int, tier: str = "basic", banned: list[str] | None = None):
    issues = validate_thread(posts, 280, banned) if len(posts) > 1 else validate_text(posts[0], max_length, banned)
    score = (score_thread("\n---\n".join(posts)) if len(posts) > 1 else score_post(posts[0], tier=tier)).total
    return issues, score


# ---------------------------------------------------------------- templates (no LLM)
def _highlights(md: str) -> list[str]:
    out = []
    for line in md.splitlines():
        m = re.match(r"^\s*[-*+]\s+(.+)", line)
        if not m:
            continue
        s = re.sub(r"\s+by @[\w-]+ in https?://\S+", "", m.group(1))
        s = re.sub(r"\(#\d+\)|\[([^\]]+)\]\([^)]+\)", lambda x: x.group(1) or "", s)
        s = re.sub(r"[*_`]", "", s).strip()
        if len(s) > 3 and not re.match(r"(?i)(full changelog|new contributors|chore|ci|docs|build|test)\b", s):
            out.append(s if len(s) <= 80 else s[:77] + "...")
    return out


def _fit(build, n_max: int, max_length: int) -> str:
    for n in range(n_max, -1, -1):
        text = build(n)
        if weighted_length(text) <= max_length:
            return text
    return build(0)[: max_length - 3] + "..."


def _first_sentences(text: str, limit: int) -> str:
    out = ""
    for s in re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", " ", text).strip()):
        if weighted_length((out + " " + s).strip()) > limit:
            break
        out = (out + " " + s).strip()
    return out or text[: limit - 3] + "..."


def template_post(c: Candidate, cfg: Config, project: str) -> str:
    L = cfg.max_length
    link = c.url or cfg.link or ""
    tail = f"\n\n{link}" if link else ""
    if c.kind == "release":
        hl = _highlights(c.body)
        return _fit(lambda n: f"🚀 {c.title.replace(' released', '')} is out!" + ("\n\n" + "\n".join(f"• {h}" for h in hl[:n]) if n else "") + tail, min(4, len(hl)), L)
    if c.kind == "commits":
        items = [l[2:] for l in c.body.splitlines() if l.startswith("- ")]
        return _fit(lambda n: f"Shipped in {project} recently:\n\n" + "\n".join(f"• {i}" for i in items[:n]) + "\n\nWhich one should I write about next?" + tail, len(items), L)
    if c.kind == "pr":
        return _fit(lambda n: f"Just merged in {project}: {c.title}." + ("\n\nWhat would you use it for?" if n else "") + tail, 1, L)
    if c.kind == "contributors":
        items = [l[2:] for l in c.body.splitlines() if l.startswith("- ")]
        return _fit(lambda n: f"Looking for a first open-source contribution? {project} has good first issues:\n\n" + "\n".join(f"• {i}" for i in items[:n]) + tail, len(items), L)
    if c.kind == "feed":
        return _fit(lambda n: c.title + (f"\n\n{_first_sentences(c.body, 140)}" if n and c.body else "") + tail, 1, L)
    if c.kind in {"inbox", "linkedin"}:
        return _first_sentences(c.short(), L - (24 if link and c.kind == "linkedin" else 0)) + (tail if c.kind == "linkedin" and link else "")
    return c.title  # evergreen: written by you as a post


# ---------------------------------------------------------------- LLM
def _parse(raw: str) -> list[str]:
    m = re.search(r"\{.*\}", raw, re.S)
    if m:
        try:
            data = json.loads(m.group(0))
            posts = [p.strip() for p in data.get("posts", []) if isinstance(p, str) and p.strip()]
            if posts:
                return posts
        except json.JSONDecodeError:
            pass
    return [p.strip() for p in re.split(r"\n\s*---\s*\n", raw.strip()) if p.strip()]


def make_llm(cfg: Config):
    """An LLM client if a key is configured, else None (templates are used)."""
    from ..agent import LLM, PROVIDERS

    provider = cfg.llm.provider or "anthropic"
    key = os.environ.get("X_AGENT_API_KEY")
    if provider == "anthropic":
        if not (key or os.environ.get("ANTHROPIC_API_KEY")):
            return None
        return LLM("anthropic", cfg.llm.model or "claude-sonnet-5-5", api_key=key)
    env = PROVIDERS.get(provider, (None, "OPENAI_API_KEY"))[1]
    if provider not in {"ollama", "lmstudio"} and not (key or (env and os.environ.get(env))):
        return None
    if not cfg.llm.model:
        return None
    return LLM(provider, cfg.llm.model, base_url=cfg.llm.base_url, api_key=key)


def write(c: Candidate, cfg: Config, project: str, llm=None, attempts: int = 3) -> Draft | None:
    if llm is None:
        posts = [template_post(c, cfg, project)]
        issues, score = _check(posts, cfg.max_length, cfg.tier, cfg.banned_words)
        return Draft(c, posts, score, issues, "template") if not _blocking(issues) else None

    limit = 280 - 6 if cfg.tier == "basic" else cfg.max_length
    system = SYSTEM.format(voice=cfg.voice, hashtags=1, limit=limit, tier_rules=TIER_RULES.get(cfg.tier, TIER_RULES["basic"]))
    if cfg.account.summary():
        system += "\n\nAbout the account (stay on-brand; never post about the 'never' topics):\n" + cfg.account.summary()
    if cfg.banned_words:
        system += "\nNever use these words or phrases: " + ", ".join(cfg.banned_words)
    material = f"Project: {project}\nLink: {c.url or cfg.link or 'none'}\nTask: {KIND_GOALS.get(c.kind, KIND_GOALS['inbox'])}\n\n<material>\n{c.short()}\n</material>"
    messages = [{"role": "user", "content": material}]
    best: Draft | None = None
    for _ in range(attempts):
        try:
            raw = llm.chat(system, messages)
        except Exception:
            break
        posts = _parse(raw)
        if not posts:
            continue
        issues, score = _check(posts, cfg.max_length, cfg.tier, cfg.banned_words)
        problems = _blocking(issues)
        if not problems and score >= cfg.min_score:
            return Draft(c, posts, score, issues, "llm")
        if not problems and (best is None or score > best.score):
            best = Draft(c, posts, score, issues, "llm")
        feedback = [f"- {i.where() or 'post'}: {i.message}" for i in problems]
        if not problems:
            feedback.append(f"- Reach score {score}/100 is below {cfg.min_score}: sharpen the hook with a concrete fact from the material and end with a real question.")
        messages += [{"role": "assistant", "content": raw}, {"role": "user", "content": "Fix these and reply with the full JSON again:\n" + "\n".join(feedback)}]
    if best and best.score >= cfg.min_score:
        return best
    # The model could not produce a valid draft: fall back to the template.
    return write(c, cfg, project, None)
