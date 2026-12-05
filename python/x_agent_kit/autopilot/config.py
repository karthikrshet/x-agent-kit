"""Autopilot configuration, read from x-agent-kit.yml (the `autopilot:` section)."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

TIME_RE = re.compile(r"^([01]\d|2[0-3]):([0-5]\d)$")


@dataclass
class Sources:
    git: bool = True
    github: bool = True
    # More GitHub repos to post about: "owner/name", or "owner/*" for every public,
    # non-fork, non-archived repo of that owner pushed in the last 7 days.
    repos: list[str] = field(default_factory=list)
    inbox: str | None = "content/inbox"
    linkedin_export: str | None = None
    feeds: list[str] = field(default_factory=list)
    evergreen: list[str] = field(default_factory=list)


@dataclass
class LLMConfig:
    provider: str = "anthropic"
    model: str | None = None
    base_url: str | None = None


@dataclass
class Account:
    """Who you are on X. Every writer (LLM prompts, agents) uses this to stay on-brand."""
    niche: str | None = None  # e.g. "open-source developer tools"
    audience: str | None = None  # e.g. "backend developers and indie hackers"
    offer: str | None = None  # what you want people to try, read or join
    goals: list[str] = field(default_factory=list)  # e.g. ["GitHub stars", "newsletter signups"]
    topics: list[str] = field(default_factory=list)
    avoid: list[str] = field(default_factory=list)  # topics you never post about

    def summary(self) -> str:
        parts = [("Niche", self.niche), ("Audience", self.audience), ("Offer", self.offer),
                 ("Goals", ", ".join(self.goals)), ("Topics", ", ".join(self.topics)), ("Never post about", ", ".join(self.avoid))]
        return "\n".join(f"{k}: {v}" for k, v in parts if v)


@dataclass
class Config:
    enabled: bool = True
    mode: str = "review"  # review: open a PR with drafts | auto: schedule them directly | manual: an issue to copy from
    timezone: str = "UTC"
    posts_per_day: int = 2
    post_times: list[str] = field(default_factory=lambda: ["09:30", "19:00"])
    min_score: int = 55
    tier: str = "basic"  # basic: 280 per post · premium: long posts up to 25,000
    max_length: int = 0  # 0 = by tier
    also: list[str] = field(default_factory=list)  # cross-post: bluesky, linkedin
    voice: str = "friendly, specific, developer to developer"
    project: str | None = None  # display name; defaults to the repo name
    link: str | None = None  # project URL for posts
    queue_file: str = "x-queue.yaml"
    state_file: str = ".x-agent-kit/state.json"
    banned_words: list[str] = field(default_factory=list)  # never post these (brand safety)
    api_costs: dict = field(default_factory=dict)  # override X API prices used by `x-autopilot cost`
    sources: Sources = field(default_factory=Sources)
    llm: LLMConfig = field(default_factory=LLMConfig)
    account: Account = field(default_factory=Account)

    def __post_init__(self) -> None:
        if not self.max_length:
            self.max_length = 25_000 if self.tier == "premium" else 280

    def validate(self) -> list[str]:
        errors = []
        if self.tier not in {"basic", "premium"}:
            errors.append(f"autopilot.tier must be 'basic' or 'premium', not {self.tier!r}")
        if self.mode not in {"review", "auto", "manual"}:
            errors.append(f"autopilot.mode must be 'review', 'auto' or 'manual', not {self.mode!r}")
        if not 1 <= self.posts_per_day <= 8:
            errors.append("autopilot.posts_per_day must be between 1 and 8 (X down-ranks bursts)")
        bad = [t for t in self.post_times if not TIME_RE.match(str(t))]
        if bad:
            errors.append(f"autopilot.post_times must be HH:MM, got {bad}")
        if len(self.post_times) < self.posts_per_day:
            errors.append("autopilot.post_times needs at least posts_per_day entries")
        unknown = set(self.also) - {"bluesky", "linkedin"}
        if unknown:
            errors.append(f"autopilot.also supports bluesky and linkedin, not {sorted(unknown)}")
        try:
            from zoneinfo import ZoneInfo

            ZoneInfo(self.timezone)
        except Exception:
            errors.append(f"autopilot.timezone {self.timezone!r} is not a valid IANA timezone")
        return errors


def _merge(cls, data: dict[str, Any] | None):
    data = data or {}
    known = {k: v for k, v in data.items() if k in cls.__dataclass_fields__}
    return cls(**known)


def load_config(path: str | Path = "x-agent-kit.yml") -> Config:
    p = Path(path)
    raw = yaml.safe_load(p.read_text(encoding="utf-8")) if p.exists() else {}
    section = (raw or {}).get("autopilot", raw or {}) or {}
    cfg = _merge(Config, {k: v for k, v in section.items() if k not in {"sources", "llm", "account"}})
    cfg.sources = _merge(Sources, section.get("sources"))
    cfg.llm = _merge(LLMConfig, section.get("llm"))
    cfg.account = _merge(Account, (raw or {}).get("account") or section.get("account"))
    cfg.post_times = [str(t) for t in cfg.post_times]
    return cfg
