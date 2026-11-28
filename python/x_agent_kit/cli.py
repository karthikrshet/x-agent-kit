"""x-validate: lint X posts, threads and x-queue.yaml files.

Examples:
  x-validate queue x-queue.yaml
  x-validate queue x-queue.yaml --format github --strict
  x-validate text "Shipping v1 today 🚀"
  x-validate thread examples/launch-thread.md
  cat draft.md | x-validate thread -
  x-validate score "I cut CI from 14 min to 3 with one cache key. What's your slowest step?"
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone

from . import __version__
from .scoring import score_post, score_thread
from .validator import Issue, Report, validate_queue_file, validate_text, validate_thread, weighted_length


def _read(src: str) -> str:
    if src == "-":
        return sys.stdin.read()
    with open(src, encoding="utf-8") as f:
        return f.read()


def _print(report: Report, fmt: str, path: str | None, strict: bool) -> None:
    if fmt == "json":
        print(json.dumps(report.to_dict(), indent=2, ensure_ascii=False))
        return
    if fmt == "github":
        for i in report.issues:
            level = "error" if i.level == "error" or strict else "warning"
            loc = f" file={path}" if path else ""
            if path and i.line:
                loc += f",line={i.line}"
            msg = f"{i.where()} {i.message} ({i.code})".strip()
            print(f"::{level}{loc}::{msg}")
    for i in report.issues:
        if fmt == "github":
            break
        icon = "✗" if i.level == "error" else "⚠"
        where = f" {i.where()}" if i.where() else ""
        line = f":{i.line}" if i.line else ""
        print(f"{icon} {i.level}{where}{(' ' + path + line) if path else ''}: {i.message} [{i.code}]")
    summary = f"{report.checked} item(s) checked, {len(report.errors)} error(s), {len(report.warnings)} warning(s)"
    print(("✓ " if report.ok(strict) else "✗ ") + summary, file=sys.stderr if fmt == "github" else sys.stdout)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="x-validate", description="Validate X posts, threads and post queues.")
    p.add_argument("--version", action="version", version=f"x-agent-kit {__version__}")
    p.add_argument("--max-length", type=int, default=None, help="Max weighted length (default: by --tier)")
    p.add_argument("--tier", choices=["basic", "premium"], default=os.environ.get("X_ACCOUNT_TIER", "basic").lower() if os.environ.get("X_ACCOUNT_TIER", "basic").lower() in {"basic", "premium"} else "basic",
                   help="Account tier: basic (280 per post) or premium (25,000). Default: $X_ACCOUNT_TIER or basic")
    p.add_argument("--strict", action="store_true", help="Treat warnings as errors")
    p.add_argument("--ban-file", help="File with one banned word or phrase per line (brand safety)")
    p.add_argument("--format", choices=["text", "json", "github"], default="text")
    sub = p.add_subparsers(dest="cmd", required=True)

    q = sub.add_parser("queue", help="Validate one or more x-queue.yaml files")
    q.add_argument("paths", nargs="+")
    q.add_argument("--min-gap", type=int, default=10, help="Min minutes between posts before warning")
    q.add_argument("--max-per-day", type=int, default=8)

    t = sub.add_parser("text", help="Validate a single post")
    t.add_argument("text", nargs="+")

    th = sub.add_parser("thread", help="Validate thread files ('---' separates posts); '-' reads stdin")
    th.add_argument("paths", nargs="+")

    sc = sub.add_parser("score", help="Heuristic reach score (0-100) for a post, or a thread with --thread FILE")
    sc.add_argument("text", nargs="*")
    sc.add_argument("--thread", metavar="FILE", help="Score a thread file instead ('-' for stdin)")

    args = p.parse_args(argv)
    if args.max_length is None:
        args.max_length = 25_000 if args.tier == "premium" else 280
    banned = [l.strip() for l in open(args.ban_file, encoding="utf-8") if l.strip() and not l.startswith("#")] if args.ban_file else []
    ok = True

    if args.cmd == "queue":
        for path in args.paths:
            report = validate_queue_file(
                path,
                max_length=args.max_length,
                now=datetime.now(timezone.utc),
                min_gap_minutes=args.min_gap,
                max_per_day=args.max_per_day,
            )
            _print(report, args.format, path, args.strict)
            ok = ok and report.ok(args.strict)
    elif args.cmd == "text":
        text = " ".join(args.text)
        report = Report(checked=1)
        report.extend(validate_text(text, args.max_length, banned))
        if args.format == "text":
            print(f"{weighted_length(text)}/{args.max_length} weighted characters")
        _print(report, args.format, None, args.strict)
        ok = report.ok(args.strict)
    elif args.cmd == "thread":
        for path in args.paths:
            report = Report(checked=1)
            report.extend(validate_thread(_read(path), args.max_length, banned))
            _print(report, args.format, None if path == "-" else path, args.strict)
            ok = ok and report.ok(args.strict)

    elif args.cmd == "score":
        s = score_thread(_read(args.thread)) if args.thread else score_post(" ".join(args.text), tier=args.tier)
        if args.format == "json":
            print(json.dumps({"total": s.total, "grade": s.grade, "breakdown": s.breakdown, "tips": s.tips}, indent=2))
        else:
            print(f"Reach score: {s.total}/100 (grade {s.grade})")
            for k, v in s.breakdown.items():
                print(f"  {k:<13} {v}")
            for tip in s.tips:
                print(f"  → {tip}")
        ok = True

    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
