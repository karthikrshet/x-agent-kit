"""x-research: find which post patterns work in a niche, from data you have.

  x-research posts.json                 posts from x_search_recent / the X API (with public_metrics)
  x-research pasted.txt                 posts you copied from the app, separated by ---,
                                        with optional metric lines: "likes: 120  replies: 14"
  x-research --search '"mcp server" -is:retweet lang:en' --max 50   (needs X_BEARER_TOKEN)

It classifies every post (hook pattern, format, length, link, question ending,
hashtags, emoji) and, when metrics are present, shows which patterns earn the most
engagement relative to the median, so you know what to try next.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import statistics
import sys
import urllib.parse
import urllib.request
from collections import defaultdict
from dataclasses import asdict, dataclass, field
from pathlib import Path

from .validator import weighted_length

URL = re.compile(r"https?://\S+")
HASHTAG = re.compile(r"(?:^|\s)#\w+")
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")
METRIC = re.compile(r"(likes?|replies|reposts?|retweets?|quotes?|bookmarks?|impressions?|views?)\s*[:=]\s*([\d,.]+\s*[kKmM]?)", re.I)

# Ordered: the first matching pattern wins.
HOOKS: list[tuple[str, re.Pattern]] = [
    ("question", re.compile(r"^[^.!\n]{0,140}\?")),
    ("how-to", re.compile(r"^(how (to|i|we)|here'?s how|step[- ]by[- ]step)", re.I)),
    ("list", re.compile(r"^(\d+|three|five|seven|ten)\s+\w+", re.I)),
    ("mistake", re.compile(r"\b(mistake|wrong|failed|lesson|regret|don'?t make)\b", re.I)),
    ("contrarian", re.compile(r"^(stop|unpopular opinion|hot take|nobody|everyone is wrong|you don'?t need)", re.I)),
    ("before-after", re.compile(r"(→|->|\bfrom\b.+\bto\b|\bbefore\b.+\bafter\b|\binstead of\b)", re.I)),
    ("result", re.compile(r"\b\d[\d,.]*\s*(%|x|×|k|m|stars|users|signups|downloads|hours?|days?|minutes?|\$)", re.I)),
    ("story", re.compile(r"^(i |we |yesterday|last (week|year|month)|\d{1,2}(am|pm)|when i)", re.I)),
    ("announcement", re.compile(r"\b(launch(ed|ing)?|introducing|shipp?(ed|ing)|released?|is (out|live)|now available)\b", re.I)),
]


def hook_of(text: str) -> str:
    first = text.strip().split("\n", 1)[0]
    for name, pat in HOOKS:
        if pat.search(first):
            return name
    return "statement"


def _num(s: str) -> int:
    s = s.strip().replace(",", "").lower()
    mult = 1000 if s.endswith("k") else 1_000_000 if s.endswith("m") else 1
    try:
        return int(float(s.rstrip("km")) * mult)
    except ValueError:
        return 0


@dataclass
class Post:
    text: str
    likes: int = 0
    reposts: int = 0
    replies: int = 0
    quotes: int = 0
    bookmarks: int = 0
    impressions: int | None = None
    has_metrics: bool = False
    features: dict = field(default_factory=dict)

    @property
    def engagement(self) -> int:
        return self.likes + 2 * self.reposts + 3 * self.replies + 3 * self.quotes + 2 * self.bookmarks


def features(text: str) -> dict:
    length = weighted_length(text)
    return {
        "hook": hook_of(text),
        "format": "long" if length > 280 else "single",
        "length": "short (<120)" if length < 120 else "medium (120-280)" if length <= 280 else "long (>280)",
        "link": bool(URL.search(text)),
        "question_end": bool(re.search(r"\?\s*$", text.strip())),
        "hashtags": len(HASHTAG.findall(text)),
        "emoji": len(EMOJI.findall(text)),
        "line_breaks": text.count("\n") >= 2,
        "has_number": bool(re.search(r"\d", text.split("\n", 1)[0])),
    }


# ---------------------------------------------------------------- loading
def from_api_json(data) -> list[Post]:
    items = data.get("data", data) if isinstance(data, dict) else data
    out = []
    for t in items or []:
        if not isinstance(t, dict) or not t.get("text"):
            continue
        m = t.get("public_metrics") or {}
        out.append(Post(t["text"], m.get("like_count", 0), m.get("retweet_count", 0), m.get("reply_count", 0),
                        m.get("quote_count", 0), m.get("bookmark_count", 0), m.get("impression_count"), bool(m)))
    return out


def from_pasted(text: str) -> list[Post]:
    out = []
    for block in re.split(r"\n\s*---\s*\n", text):
        lines, metrics = [], {}
        for line in block.strip().splitlines():
            found = METRIC.findall(line)
            if found and len(METRIC.sub("", line).strip(" ·|,")) < 3:
                for k, v in found:
                    metrics[k.lower().rstrip("s").replace("retweet", "repost").replace("view", "impression")] = _num(v)
            else:
                lines.append(line)
        body = "\n".join(lines).strip()
        if body:
            out.append(Post(body, metrics.get("like", 0), metrics.get("repost", 0), metrics.get("reply", 0) + metrics.get("replie", 0),
                            metrics.get("quote", 0), metrics.get("bookmark", 0), metrics.get("impression"), bool(metrics)))
    return out


def load(path: str) -> list[Post]:
    raw = sys.stdin.read() if path == "-" else Path(path).read_text(encoding="utf-8")
    try:
        return from_api_json(json.loads(raw))
    except (json.JSONDecodeError, AttributeError):
        return from_pasted(raw)


def search_api(query: str, max_results: int = 50) -> list[Post]:
    token = os.environ.get("X_BEARER_TOKEN")
    if not token:
        raise SystemExit("--search needs X_BEARER_TOKEN (or export posts to a file and pass it instead)")
    base = os.environ.get("X_API_BASE", "https://api.twitter.com")
    q = urllib.parse.urlencode({"query": query, "max_results": max(10, min(100, max_results)), "tweet.fields": "public_metrics,created_at"})
    req = urllib.request.Request(f"{base}/2/tweets/search/recent?{q}", headers={"Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return from_api_json(json.loads(r.read().decode("utf-8")))


# ---------------------------------------------------------------- analysis
@dataclass
class Finding:
    feature: str
    value: str
    posts: int
    median: float
    lift: float  # median engagement vs overall median


def analyze(posts: list[Post]) -> dict:
    for p in posts:
        p.features = features(p.text)
    measured = [p for p in posts if p.has_metrics]
    counts: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for p in posts:
        for k, v in p.features.items():
            counts[k][str(v)] += 1
    findings: list[Finding] = []
    if len(measured) >= 5:
        overall = statistics.median(p.engagement for p in measured) or 1
        groups: dict[tuple[str, str], list[int]] = defaultdict(list)
        for p in measured:
            for k in ("hook", "format", "length", "link", "question_end", "line_breaks", "has_number"):
                groups[(k, str(p.features[k]))].append(p.engagement)
        for (k, v), vals in groups.items():
            if len(vals) >= 2:
                med = statistics.median(vals)
                findings.append(Finding(k, v, len(vals), med, round(med / overall, 2)))
        findings.sort(key=lambda f: f.lift, reverse=True)
    top = sorted(measured, key=lambda p: p.engagement, reverse=True)[:5]
    return {"posts": len(posts), "measured": len(measured), "counts": {k: dict(v) for k, v in counts.items()},
            "findings": [asdict(f) for f in findings], "top": [{"engagement": p.engagement, **p.features, "text": p.text[:200]} for p in top]}


LABEL = {"hook": "Hook", "format": "Format", "length": "Length", "link": "Has link", "question_end": "Ends with a question",
         "line_breaks": "Uses line breaks", "has_number": "Number in first line"}


def render(r: dict) -> str:
    out = [f"# Pattern research: {r['posts']} posts ({r['measured']} with metrics)", ""]
    hooks = sorted(r["counts"].get("hook", {}).items(), key=lambda kv: -kv[1])
    out += ["## What people post", "", "| Hook pattern | Posts |", "|---|---:|"] + [f"| {k} | {v} |" for k, v in hooks]
    if r["findings"]:
        out += ["", "## What performs (median engagement vs overall median)", "", "| Pattern | Posts | Lift |", "|---|---:|---:|"]
        for f in r["findings"][:12]:
            out.append(f"| {LABEL.get(f['feature'], f['feature'])}: {f['value']} | {f['posts']} | {f['lift']:.2f}× |")
        best = [f for f in r["findings"] if f["lift"] > 1.15][:3]
        out += ["", "## Try next", ""]
        out += [f"- **{LABEL.get(f['feature'], f['feature'])}: {f['value']}** posts ran {f['lift']:.1f}× the median ({f['posts']} posts)." for f in best] or ["- No pattern stands out yet. Collect more posts with metrics."]
        out.append("- Small samples are hints, not proof: test one change at a time (see the x-ab-tester agent).")
    else:
        out += ["", "_Add metrics (likes, replies, reposts…) to at least 5 posts to see what performs._"]
    if r["top"]:
        out += ["", "## Top posts", ""] + [f"- **{t['engagement']}** · {t['hook']} · {t['length']} · {t['text'][:110].replace(chr(10), ' ')}…" for t in r["top"]]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="x-research", description="Find which X post patterns perform, from posts you have.")
    p.add_argument("source", nargs="?", help="JSON from the X API / x_search_recent, or a text file of pasted posts ('-' for stdin)")
    p.add_argument("--search", help="Search recent posts via the X API (needs X_BEARER_TOKEN)")
    p.add_argument("--max", type=int, default=50)
    p.add_argument("--format", choices=["text", "json"], default="text")
    a = p.parse_args(argv)
    if not a.source and not a.search:
        p.error("give a file or --search")
    posts = search_api(a.search, a.max) if a.search else load(a.source)
    r = analyze(posts)
    print(json.dumps(r, indent=2, ensure_ascii=False) if a.format == "json" else render(r))
    return 0


if __name__ == "__main__":
    sys.exit(main())
