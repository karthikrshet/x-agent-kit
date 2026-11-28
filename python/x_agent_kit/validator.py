"""Validation rules for X posts, threads and the x-queue.yaml post queue.

Errors block publishing (the post would be rejected by X or break the queue).
Warnings flag things that hurt reach or look spammy under X's automation rules.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Iterable

import yaml

from ._compat import ensure_pkg_resources

ensure_pkg_resources()
from twitter_text import parse_tweet  # noqa: E402

DEFAULT_MAX = 280
THREAD_BREAK = re.compile(r"\n\s*---\s*\n")
HASHTAG = re.compile(r"(?:^|\s)#\w+")
MENTION = re.compile(r"(?:^|\s)@\w{1,15}")
URL = re.compile(r"https?://\S+")
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$")
SPAM_PHRASES = [
    "follow for follow",
    "f4f",
    "like for like",
    "l4l",
    "retweet to win",
    "rt to win",
    "dm me for",
    "100% guaranteed",
    "click the link in bio",
]
VALID_STATUS = {"pending", "posted", "failed"}


@dataclass
class Issue:
    level: str  # "error" | "warning"
    code: str
    message: str
    item: str | None = None  # queue item id
    post: int | None = None  # 1-based post index in a thread
    line: int | None = None  # line in the queue file, when known

    def where(self) -> str:
        parts = []
        if self.item:
            parts.append(f"[{self.item}]")
        if self.post:
            parts.append(f"post {self.post}")
        return " ".join(parts)


@dataclass
class Report:
    issues: list[Issue] = field(default_factory=list)
    checked: int = 0

    @property
    def errors(self) -> list[Issue]:
        return [i for i in self.issues if i.level == "error"]

    @property
    def warnings(self) -> list[Issue]:
        return [i for i in self.issues if i.level == "warning"]

    def ok(self, strict: bool = False) -> bool:
        return not self.errors and not (strict and self.warnings)

    def extend(self, issues: Iterable[Issue]) -> None:
        self.issues.extend(issues)

    def to_dict(self) -> dict[str, Any]:
        return {
            "checked": self.checked,
            "errors": len(self.errors),
            "warnings": len(self.warnings),
            "issues": [asdict(i) for i in self.issues],
        }


def weighted_length(text: str) -> int:
    """Length as X counts it: URLs = 23, emoji and CJK = 2."""
    return parse_tweet(text).weightedLength


def _tag(issues: list[Issue], item: str | None = None, post: int | None = None) -> list[Issue]:
    for i in issues:
        i.item = i.item or item
        i.post = i.post or post
    return issues


def validate_text(text: str, max_length: int = DEFAULT_MAX, banned: list[str] | None = None) -> list[Issue]:
    """Validate a single post. `banned` is your brand-safety word list."""
    issues: list[Issue] = []
    stripped = text.strip()
    if not stripped:
        return [Issue("error", "empty", "Post is empty")]

    length = weighted_length(stripped)
    if length > max_length:
        issues.append(Issue("error", "too-long", f"{length}/{max_length} weighted characters"))

    hashtags = len(HASHTAG.findall(stripped))
    if hashtags > 2:
        issues.append(Issue("warning", "hashtags", f"{hashtags} hashtags; 1-2 reads better and looks less spammy"))

    mentions = len(MENTION.findall(stripped))
    if mentions > 5:
        issues.append(Issue("warning", "mentions", f"{mentions} @mentions; mass-mentioning can be flagged as spam"))

    lower = stripped.lower()
    for phrase in SPAM_PHRASES:
        if phrase in lower:
            issues.append(Issue("warning", "spam-phrase", f'Contains "{phrase}", which X treats as engagement bait'))

    # Ignore code spans, URLs and identifiers like X_API_KEY when checking for shouting.
    prose = re.sub(r"`[^`]*`|https?://\S+|\S*[_\d]\S*", " ", stripped)
    letters = [c for c in prose if c.isalpha()]
    if len(letters) >= 20 and sum(c.isupper() for c in letters) / len(letters) > 0.7:
        issues.append(Issue("warning", "all-caps", "Mostly uppercase; reads as shouting"))

    for word in banned or []:
        w = word.strip()
        if w and re.search(r"(?<!\w)" + re.escape(w.lower()) + r"(?!\w)", lower):
            issues.append(Issue("error", "banned-word", f'Contains "{w}" from your banned words list'))

    if re.search(r"(.)\1{5,}", stripped):
        issues.append(Issue("warning", "repeated-chars", "Long run of repeated characters"))

    return issues


def split_explicit(text: str) -> list[str]:
    return [p.strip() for p in THREAD_BREAK.split(text) if p.strip()]


def validate_thread(text_or_posts: str | list[str], max_length: int = DEFAULT_MAX, banned: list[str] | None = None) -> list[Issue]:
    """Validate a thread given as a list of posts or text with '---' separators.

    Chunks longer than the limit are warnings, because x-agent-kit auto-splits them.
    """
    posts = text_or_posts if isinstance(text_or_posts, list) else split_explicit(text_or_posts)
    if not posts:
        return [Issue("error", "empty", "Thread is empty")]

    issues: list[Issue] = []
    numbering_room = 6 if len(posts) > 1 else 0
    for n, post in enumerate(posts, start=1):
        for i in validate_text(post, max_length - numbering_room, banned):
            if i.code == "too-long":
                i.level = "warning"
                i.code = "will-split"
                i.message += "; this chunk will be auto-split into more posts"
            issues.append(_tag([i], post=n)[0])

    if len(posts) > 1 and URL.search(posts[0]):
        issues.append(Issue("warning", "link-first", "Link in the first post; put links in the last post for better reach", post=1))
    if len(posts) > 15:
        issues.append(Issue("warning", "long-thread", f"{len(posts)} posts; threads over ~10 lose most readers"))

    seen: dict[str, int] = {}
    for n, post in enumerate(posts, start=1):
        key = post.strip().lower()
        if key in seen:
            issues.append(Issue("error", "duplicate-post", f"Same text as post {seen[key]}", post=n))
        seen.setdefault(key, n)
    return issues


def _parse_time(value: Any) -> tuple[datetime | None, str | None]:
    if isinstance(value, datetime):
        dt = value
    else:
        try:
            dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        except ValueError:
            return None, f"Invalid ISO 8601 time: {value!r}"
    if dt.tzinfo is None:
        return dt, "Time has no timezone offset (add e.g. +05:30 or Z), so it is ambiguous"
    return dt, None


def _line_map(raw: str) -> dict[str, int]:
    """Best-effort map of queue item id -> line number for annotations."""
    lines: dict[str, int] = {}
    for n, line in enumerate(raw.splitlines(), start=1):
        m = re.match(r"\s*-?\s*id:\s*['\"]?([^'\"#\s]+)", line)
        if m and m.group(1) not in lines:
            lines[m.group(1)] = n
    return lines


def validate_queue(
    data: Any,
    max_length: int = DEFAULT_MAX,
    now: datetime | None = None,
    min_gap_minutes: int = 10,
    max_per_day: int = 8,
) -> Report:
    """Validate a parsed x-queue.yaml document."""
    report = Report()
    if data is None:
        data = {"posts": []}
    if not isinstance(data, dict) or not isinstance(data.get("posts", []), list):
        report.issues.append(Issue("error", "schema", "Queue must be a mapping with a 'posts' list"))
        return report

    posts = data.get("posts") or []
    ids: set[str] = set()
    texts: dict[str, str] = {}
    times: list[tuple[datetime, str]] = []

    for idx, item in enumerate(posts, start=1):
        report.checked += 1
        if not isinstance(item, dict):
            report.issues.append(Issue("error", "schema", f"Item #{idx} must be a mapping"))
            continue
        item_id = str(item.get("id", "")).strip() or f"#{idx}"
        tag = lambda xs: _tag(xs, item=item_id)  # noqa: E731

        unknown = set(item) - {"id", "at", "text", "thread", "status", "posted_at", "urls", "error", "source", "also", "also_urls", "also_errors"}
        if unknown:
            report.extend(tag([Issue("warning", "unknown-field", f"Unknown field(s): {', '.join(sorted(unknown))}")]))

        if "id" not in item:
            report.extend(tag([Issue("error", "missing-id", "Missing 'id'")]))
        elif not ID_RE.match(item_id):
            report.extend(tag([Issue("error", "bad-id", "id must be 1-64 chars of letters, digits, '-', '_' or '.'")]))
        elif item_id in ids:
            report.extend(tag([Issue("error", "duplicate-id", f"Duplicate id '{item_id}'")]))
        ids.add(item_id)

        status = item.get("status", "pending")
        if status not in VALID_STATUS:
            report.extend(tag([Issue("error", "bad-status", f"status must be one of {sorted(VALID_STATUS)}")]))

        thread = item.get("thread", False)
        if not isinstance(thread, bool):
            report.extend(tag([Issue("error", "bad-thread", "'thread' must be true or false")]))

        text = item.get("text")
        if not isinstance(text, str) or not text.strip():
            report.extend(tag([Issue("error", "missing-text", "Missing or empty 'text'")]))
            text = None

        if "at" not in item:
            report.extend(tag([Issue("error", "missing-at", "Missing 'at' time")]))
        else:
            dt, problem = _parse_time(item["at"])
            if problem:
                level = "error" if dt is None else "warning"
                report.extend(tag([Issue(level, "bad-time", problem)]))
            if dt is not None and dt.tzinfo is not None and status == "pending":
                times.append((dt, item_id))
                if now and dt < now - timedelta(days=1):
                    report.extend(tag([Issue("warning", "stale", "Pending item is more than a day in the past and will post immediately")]))

        if text and status == "pending":
            if thread:
                report.extend(tag(validate_thread(text, max_length)))
            else:
                if THREAD_BREAK.search(text):
                    report.extend(tag([Issue("warning", "missing-thread-flag", "Text contains '---' but thread is not true")]))
                report.extend(tag(validate_text(text, max_length)))

            key = re.sub(r"\s+", " ", text.strip().lower())
            if key in texts:
                report.extend(tag([Issue("error", "duplicate-text", f"Same text as '{texts[key]}'; X rejects duplicate posts")]))
            texts.setdefault(key, item_id)

    times.sort()
    for (a, a_id), (b, b_id) in zip(times, times[1:]):
        if b - a < timedelta(minutes=min_gap_minutes):
            report.issues.append(
                Issue("warning", "too-close", f"Scheduled {int((b - a).total_seconds() // 60)} min after '{a_id}'", item=b_id)
            )
    per_day: dict[str, int] = {}
    for dt, _ in times:
        day = dt.date().isoformat()
        per_day[day] = per_day.get(day, 0) + 1
    for day, count in per_day.items():
        if count > max_per_day:
            report.issues.append(Issue("warning", "too-many", f"{count} posts on {day} (over {max_per_day}/day)"))

    return report


def validate_queue_file(path: str | Path, **kwargs: Any) -> Report:
    path = Path(path)
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError as e:
        r = Report()
        r.issues.append(Issue("error", "io", str(e)))
        return r
    try:
        data = yaml.safe_load(raw)
    except yaml.YAMLError as e:
        r = Report()
        mark = getattr(e, "problem_mark", None)
        r.issues.append(Issue("error", "yaml", f"Invalid YAML: {e}", line=mark.line + 1 if mark else None))
        return r
    report = validate_queue(data, **kwargs)
    lines = _line_map(raw)
    for i in report.issues:
        if i.line is None and i.item in lines:
            i.line = lines[i.item]
    return report
