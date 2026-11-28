"""Weekly report + learning loop.

  x-report [--days 7]

Reads posts the queue marked as posted, fetches their public metrics from the X API,
and scores each with the weights X's open-sourced ranking favours (replies and
quotes count most). Content kinds that perform above your median get a higher
weight in the state file, so the autopilot picks more of what works.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import statistics
import sys
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable

from .config import load_config
from .scheduler import load_queue
from .state import load_state, save_state

ID_RE = re.compile(r"/status/(\d+)")


@dataclass
class PostStat:
    id: str
    kind: str
    text: str
    url: str
    likes: int = 0
    reposts: int = 0
    replies: int = 0
    quotes: int = 0
    bookmarks: int = 0
    impressions: int | None = None

    @property
    def engagement(self) -> int:
        return self.likes + 2 * self.reposts + 3 * self.replies + 3 * self.quotes + 2 * self.bookmarks


def fetch_metrics_x(ids: list[str]) -> dict[str, dict]:
    """Public metrics for up to 100 post IDs (needs X_BEARER_TOKEN)."""
    token = os.environ.get("X_BEARER_TOKEN")
    if not token or not ids:
        return {}
    base = os.environ.get("X_API_BASE", "https://api.twitter.com")
    req = urllib.request.Request(f"{base}/2/tweets?ids={','.join(ids[:100])}&tweet.fields=public_metrics", headers={"Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.loads(r.read().decode("utf-8"))
    return {t["id"]: t.get("public_metrics", {}) for t in data.get("data", [])}


def collect(queue: dict, days: int, now: datetime, fetch: Callable[[list[str]], dict[str, dict]]) -> list[PostStat]:
    stats: list[PostStat] = []
    for p in queue["posts"]:
        if p.get("status") != "posted" or not p.get("urls"):
            continue
        when = p.get("posted_at") or p.get("at")
        try:
            dt = datetime.fromisoformat(str(when).replace("Z", "+00:00"))
        except ValueError:
            continue
        if dt.tzinfo is None or dt < now - timedelta(days=days):
            continue
        m = ID_RE.search(p["urls"][0])
        if m:
            stats.append(PostStat(m.group(1), p.get("source", "manual"), p.get("text", "").split("\n---\n")[0], p["urls"][0]))
    metrics = fetch([s.id for s in stats]) if stats else {}
    for s in stats:
        m = metrics.get(s.id, {})
        s.likes, s.reposts, s.replies = m.get("like_count", 0), m.get("retweet_count", 0), m.get("reply_count", 0)
        s.quotes, s.bookmarks, s.impressions = m.get("quote_count", 0), m.get("bookmark_count", 0), m.get("impression_count")
    return stats


def from_manual_csv(path: str | Path) -> list[PostStat]:
    """Metrics you read off X's analytics screen, one row per post.

    Columns (header names, any order; missing ones count as 0):
    url, kind, text, impressions, likes, reposts, replies, quotes, bookmarks
    """
    out = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for i, row in enumerate(csv.DictReader(f), start=1):
            n = lambda k: int(float((row.get(k) or "0").replace(",", "") or 0))  # noqa: E731
            m = ID_RE.search(row.get("url") or "")
            out.append(PostStat(m.group(1) if m else f"row{i}", (row.get("kind") or "manual").strip(), row.get("text") or "", row.get("url") or "",
                                n("likes"), n("reposts"), n("replies"), n("quotes"), n("bookmarks"), n("impressions") if row.get("impressions") else None))
    return out


def learn(stats: list[PostStat], weights: dict[str, float]) -> dict[str, float]:
    """Move each kind's weight 30% of the way toward (its median / overall median), within 0.5-2.0."""
    if len(stats) < 3:
        return dict(weights)
    overall = statistics.median(s.engagement for s in stats) or 1
    out = dict(weights)
    for kind in {s.kind for s in stats}:
        kind_median = statistics.median(s.engagement for s in stats if s.kind == kind)
        target = max(0.5, min(2.0, kind_median / overall))
        out[kind] = round(0.7 * weights.get(kind, 1.0) + 0.3 * target, 3)
    return out


def render(stats: list[PostStat], before: dict[str, float], after: dict[str, float], days: int) -> str:
    lines = [f"# 📊 X report: last {days} days", ""]
    if not stats:
        return "\n".join(lines + ["No posted items with URLs in this period yet."])
    total = sum(s.engagement for s in stats)
    lines += [f"**{len(stats)} posts · engagement score {total}** (likes + 2×reposts + 3×replies + 3×quotes + 2×bookmarks)", ""]
    lines += ["## Top posts", ""]
    for s in sorted(stats, key=lambda s: s.engagement, reverse=True)[:3]:
        imp = f" · {s.impressions} impressions" if s.impressions is not None else ""
        lines.append(f"- **{s.engagement}** · {s.kind} · {s.replies} replies, {s.likes} likes{imp} · [{s.text[:70]}…]({s.url})")
    lines += ["", "## By content kind", "", "| Kind | Posts | Median score | Weight |", "|---|---:|---:|---|"]
    for kind in sorted({s.kind for s in stats}):
        ks = [s.engagement for s in stats if s.kind == kind]
        b, a = before.get(kind, 1.0), after.get(kind, 1.0)
        arrow = "↑" if a > b + 0.005 else "↓" if a < b - 0.005 else "→"
        lines.append(f"| {kind} | {len(ks)} | {statistics.median(ks):g} | {b:.2f} {arrow} {a:.2f} |")
    no_replies = sum(1 for s in stats if s.replies == 0)
    lines += ["", "## Next week", ""]
    if no_replies > len(stats) / 2:
        lines.append("- Most posts got no replies: end more posts with a genuine question, and reply to every reply in the first hour.")
    best = max({s.kind for s in stats}, key=lambda k: after.get(k, 1.0))
    lines.append(f"- The autopilot will lean toward **{best}** posts, your best performer.")
    if len(stats) < 3:
        lines.append("- Fewer than 3 posts: weights are unchanged until there's more data.")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="x-report", description="Weekly X performance report and autopilot learning.")
    p.add_argument("--days", type=int, default=7)
    p.add_argument("--config", default="x-agent-kit.yml")
    p.add_argument("--repo", default=".")
    p.add_argument("--no-learn", action="store_true", help="Report only; don't update weights")
    p.add_argument("--manual", metavar="CSV", help="Use metrics typed from X's analytics screen instead of the API")
    a = p.parse_args(argv)
    root = Path(a.repo)
    cfg = load_config(root / a.config)
    state = load_state(root / cfg.state_file)
    if a.manual:
        stats = from_manual_csv(a.manual)
    else:
        stats = collect(load_queue(root / cfg.queue_file), a.days, datetime.now(timezone.utc), fetch_metrics_x)
    before = dict(state.weights)
    after = before if a.no_learn else learn(stats, before)
    md = render(stats, before, after, a.days)
    print(md)
    if not a.no_learn and after != before:
        state.weights = after
        save_state(root / cfg.state_file, state)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(md + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
