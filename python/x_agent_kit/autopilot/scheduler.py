"""Picks free posting slots: your configured times, in your timezone, never crowded."""

from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import yaml

from .config import Config

MIN_GAP = timedelta(minutes=30)
LEAD = timedelta(minutes=10)


def load_queue(path: str | Path) -> dict[str, Any]:
    p = Path(path)
    data = yaml.safe_load(p.read_text(encoding="utf-8")) if p.exists() else None
    data = data or {}
    data.setdefault("posts", [])
    for post in data["posts"]:
        # PyYAML reads unquoted timestamps as datetimes; keep ISO strings so the
        # TypeScript queue runner reads exactly what it wrote.
        if isinstance(post.get("at"), datetime):
            post["at"] = post["at"].isoformat()
    return data


def save_queue(path: str | Path, data: dict[str, Any]) -> None:
    data["posts"].sort(key=lambda p: _parse(p["at"]) or datetime.max.replace(tzinfo=ZoneInfo("UTC")))
    Path(path).write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=10_000), encoding="utf-8")


def _parse(value: Any) -> datetime | None:
    if isinstance(value, datetime):
        return value if value.tzinfo else None
    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        return dt if dt.tzinfo else None
    except ValueError:
        return None


def free_slots(cfg: Config, queue: dict[str, Any], now: datetime, days: int = 2) -> list[datetime]:
    """Up to posts_per_day free slots: today's remaining times first, else the next day's.

    A slot is skipped if it's in the past (or within 10 minutes), within 30 minutes of a
    post already in the queue, or on a day that already has posts_per_day posts.
    """
    tz = ZoneInfo(cfg.timezone)
    local_now = now.astimezone(tz)
    taken = [d for d in (_parse(p.get("at")) for p in queue["posts"] if p.get("status", "pending") != "failed") if d]
    out: list[datetime] = []
    for offset in range(days):
        day = (local_now + timedelta(days=offset)).date()
        on_day = sum(1 for d in taken if d.astimezone(tz).date() == day)
        room = cfg.posts_per_day - on_day
        for hhmm in sorted(cfg.post_times):
            if room <= 0:
                break
            h, m = map(int, hhmm.split(":"))
            slot = datetime(day.year, day.month, day.day, h, m, tzinfo=tz)
            if slot < local_now + LEAD or any(abs(slot - d) < MIN_GAP for d in taken):
                continue
            out.append(slot)
            room -= 1
        if out:
            break  # fill one day per run: a daily job keeps a steady cadence
        last = max(datetime(day.year, day.month, day.day, *map(int, t.split(":")), tzinfo=tz) for t in cfg.post_times)
        if last >= local_now + LEAD:
            break  # today still has posting times ahead but is full: don't run ahead to tomorrow
    return out
