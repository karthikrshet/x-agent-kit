"""Autopilot memory: what it has already used and posted, and what performs best.

Stored as JSON in the repo (default .x-agent-kit/state.json) so every run, on any
machine or CI runner, continues where the last one stopped.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path

MAX_SEEN = 2000


def text_hash(text: str) -> str:
    norm = re.sub(r"\s+", " ", re.sub(r"https?://\S+", "", text.lower())).strip()
    return hashlib.sha1(norm.encode("utf-8")).hexdigest()[:16]


@dataclass
class State:
    last_run: str | None = None
    seen: list[str] = field(default_factory=list)  # source item ids already turned into posts
    hashes: list[str] = field(default_factory=list)  # texts already queued or posted
    weights: dict[str, float] = field(default_factory=dict)  # learned per source kind
    evergreen_index: int = 0

    def has_seen(self, source_id: str) -> bool:
        return source_id in self.seen

    def mark_seen(self, source_id: str) -> None:
        if source_id not in self.seen:
            self.seen.append(source_id)
            del self.seen[:-MAX_SEEN]

    def has_text(self, text: str) -> bool:
        return text_hash(text) in self.hashes

    def add_text(self, text: str) -> None:
        h = text_hash(text)
        if h not in self.hashes:
            self.hashes.append(h)
            del self.hashes[:-MAX_SEEN]

    def weight(self, kind: str) -> float:
        return self.weights.get(kind, 1.0)


def load_state(path: str | Path) -> State:
    p = Path(path)
    if not p.exists():
        return State()
    data = json.loads(p.read_text(encoding="utf-8"))
    return State(**{k: v for k, v in data.items() if k in State.__dataclass_fields__})


def save_state(path: str | Path, state: State) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(asdict(state), indent=2) + "\n", encoding="utf-8")
