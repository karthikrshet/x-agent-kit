"""Where the autopilot finds things worth posting about.

Every source returns Candidates: real material (a release, a merged PR, a note you
dropped in the inbox, a LinkedIn post, a blog article) that a post can be written from.
Nothing is invented: if there is no material, the autopilot posts less.
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import subprocess
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .config import Config
from .state import State

# Base priority per kind; learned weights from the weekly report multiply these.
PRIORITY = {"release": 100, "pr": 70, "commits": 60, "inbox": 55, "linkedin": 50, "contributors": 48, "feed": 45, "evergreen": 10}
CONVENTIONAL = re.compile(r"^(feat|perf|fix)(\([^)]*\))?!?:\s*(.+)$", re.I)
UA = {"User-Agent": "x-agent-kit-autopilot"}


@dataclass
class Candidate:
    kind: str
    title: str
    body: str = ""
    url: str | None = None
    ids: list[str] = field(default_factory=list)  # source ids this candidate consumes
    priority: float = 0.0
    project: str | None = None  # set for material from another repo (sources.repos)

    def short(self, n: int = 2000) -> str:
        title = self.title.strip()
        if title and self.body and title[-1] not in ".!?:":
            title += "."
        return (title + "\n\n" + self.body).strip()[:n]


def _since(state: State, days: int = 7) -> datetime:
    """Look back a fixed window; `state.seen` prevents reuse, so material that didn't fit
    into today's slots is still picked up on the next run."""
    return datetime.now(timezone.utc) - timedelta(days=days)


# ---------------------------------------------------------------- git commits
def git_commits(state: State, repo_dir: str = ".", limit: int = 4) -> list[Candidate]:
    """User-facing conventional commits (feat/perf/fix) since the last run, as one digest."""
    since = _since(state).isoformat()
    try:
        out = subprocess.run(
            ["git", "-C", repo_dir, "log", f"--since={since}", "--no-merges", "--pretty=%H%x1f%s%x1f%b%x1e"],
            capture_output=True, text=True, check=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        return []
    picked: list[tuple[str, str]] = []
    for rec in out.split("\x1e"):
        parts = rec.strip().split("\x1f")
        if len(parts) < 2:
            continue
        sha, subject, body = parts[0], parts[1], parts[2] if len(parts) > 2 else ""
        m = CONVENTIONAL.match(subject)
        if not m or "[no-x]" in subject + body or "[skip x]" in subject + body:
            continue
        sid = f"commit:{sha[:12]}"
        if not state.has_seen(sid):
            picked.append((sid, m.group(3).strip()))
    if not picked:
        return []
    picked = picked[:limit]
    return [Candidate("commits", "Shipped recently", "\n".join(f"- {s}" for _, s in picked), ids=[i for i, _ in picked])]


# ---------------------------------------------------------------- GitHub API
def _gh_get(url: str) -> list | dict | None:
    token = os.environ.get("GITHUB_TOKEN")
    req = urllib.request.Request(url, headers={**UA, "Accept": "application/vnd.github+json", **({"Authorization": f"Bearer {token}"} if token else {})})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception:
        return None


def _gh(path: str, repo: str | None = None) -> list | dict | None:
    repo = repo or os.environ.get("GITHUB_REPOSITORY")
    if not repo:
        return None
    api = os.environ.get("GITHUB_API_URL", "https://api.github.com")
    return _gh_get(f"{api}/repos/{repo}/{path}")


def expand_repos(patterns: list[str], since: datetime) -> list[str]:
    """Turn `owner/*` into that owner's recently pushed public repos; keep `owner/name` as is.
    The repo the workflow runs in is skipped (sources.github already covers it)."""
    api = os.environ.get("GITHUB_API_URL", "https://api.github.com")
    here = (os.environ.get("GITHUB_REPOSITORY") or "").lower()
    out: list[str] = []
    for pat in patterns:
        pat = pat.strip()
        if pat.endswith("/*"):
            owner = pat[:-2]
            for r in _gh_get(f"{api}/users/{owner}/repos?type=owner&sort=pushed&per_page=100") or []:
                pushed = r.get("pushed_at")
                if r.get("fork") or r.get("archived") or r.get("private") or not pushed:
                    continue
                if datetime.fromisoformat(pushed.replace("Z", "+00:00")) >= since:
                    out.append(r["full_name"])
        elif "/" in pat:
            out.append(pat)
    seen: set[str] = set()
    return [r for r in out if r.lower() != here and not (r.lower() in seen or seen.add(r.lower()))]


def repo_commits(state: State, repo: str, limit: int = 4) -> list[Candidate]:
    """Like git_commits, but for another repo via the GitHub API."""
    since = _since(state).strftime("%Y-%m-%dT%H:%M:%SZ")
    picked: list[tuple[str, str]] = []
    for c in _gh(f"commits?since={since}&per_page=50", repo) or []:
        msg = ((c.get("commit") or {}).get("message") or "")
        subject, _, body = msg.partition("\n")
        m = CONVENTIONAL.match(subject)
        if not m or len(c.get("parents") or []) > 1 or "[no-x]" in msg or "[skip x]" in msg:
            continue
        sid = f"{repo}#commit:{(c.get('sha') or '')[:12]}"
        if not state.has_seen(sid):
            picked.append((sid, m.group(3).strip()))
    if not picked:
        return []
    picked = picked[:limit]
    name = repo.split("/")[-1]
    return [Candidate("commits", "Shipped recently", "\n".join(f"- {s}" for _, s in picked), f"https://github.com/{repo}", [i for i, _ in picked], project=name)]


def github_activity(state: State, repo: str | None = None) -> list[Candidate]:
    """Published releases, merged PRs from humans, and new good-first-issues since the last run.
    With `repo`, reads that repo instead of the current one; its ids are prefixed with it."""
    since = _since(state)
    pre = f"{repo}#" if repo else ""
    out: list[Candidate] = []
    for rel in _gh("releases?per_page=10", repo) or []:
        sid = f"{pre}release:{rel.get('id')}"
        when = rel.get("published_at")
        if rel.get("draft") or rel.get("prerelease") or state.has_seen(sid) or not when:
            continue
        if datetime.fromisoformat(when.replace("Z", "+00:00")) < since:
            continue
        out.append(Candidate("release", f"{rel.get('name') or rel.get('tag_name')} released", rel.get("body") or "", rel.get("html_url"), [sid]))
    for pr in _gh("pulls?state=closed&sort=updated&direction=desc&per_page=30", repo) or []:
        sid = f"{pre}pr:{pr.get('number')}"
        user = (pr.get("user") or {}).get("login", "")
        if not pr.get("merged_at") or state.has_seen(sid) or user.endswith("[bot]"):
            continue
        if datetime.fromisoformat(pr["merged_at"].replace("Z", "+00:00")) < since:
            continue
        out.append(Candidate("pr", pr.get("title", ""), (pr.get("body") or "")[:1500], pr.get("html_url"), [sid]))
    issues = [i for i in (_gh("issues?state=open&labels=good%20first%20issue&per_page=10", repo) or []) if "pull_request" not in i]
    fresh = [i for i in issues if not state.has_seen(f"{pre}gfi:{i.get('number')}")]
    if fresh:
        body = "\n".join(f"- #{i['number']} {i['title']}" for i in fresh[:3])
        out.append(Candidate("contributors", "Good first issues open for contributors", body, (fresh[0].get("html_url") or "").rsplit("/", 1)[0] + "?q=label%3A%22good+first+issue%22", [f"{pre}gfi:{i['number']}" for i in fresh[:3]]))
    if repo:
        for c in out:
            c.project = repo.split("/")[-1]
    return out


# ---------------------------------------------------------------- inbox
def inbox(state: State, folder: str | None) -> list[Candidate]:
    """Markdown/text notes you drop in a folder: ideas, LinkedIn drafts, talk notes, wins."""
    if not folder or not Path(folder).is_dir():
        return []
    out = []
    for f in sorted(Path(folder).glob("*")):
        if f.suffix.lower() not in {".md", ".txt"} or f.name.lower() == "readme.md":
            continue
        text = f.read_text(encoding="utf-8").strip()
        if not text:
            continue
        sid = f"inbox:{f.name}:{hashlib.sha1(text.encode()).hexdigest()[:8]}"
        if state.has_seen(sid):
            continue
        first, _, rest = text.partition("\n")
        out.append(Candidate("inbox", first.lstrip("# ").strip(), rest.strip(), ids=[sid]))
    return out


# ---------------------------------------------------------------- LinkedIn export
def linkedin_export(state: State, path: str | None, limit: int = 5) -> list[Candidate]:
    """Posts from LinkedIn's data export (Settings → Data privacy → Get a copy of your data → Shares.csv)."""
    if not path or not Path(path).is_file():
        return []
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    out = []
    for row in sorted(rows, key=lambda r: r.get("Date", ""), reverse=True):
        text = (row.get("ShareCommentary") or "").replace('""', '"').strip().strip('"')
        if len(text) < 80:
            continue
        sid = "linkedin:" + (row.get("ShareLink") or hashlib.sha1(text.encode()).hexdigest()[:12])
        if state.has_seen(sid):
            continue
        first = re.split(r"(?<=[.!?])\s|\n", text, maxsplit=1)[0]
        out.append(Candidate("linkedin", first[:140], text[:2500], row.get("SharedUrl") or None, [sid]))
        if len(out) >= limit:
            break
    return out


# ---------------------------------------------------------------- RSS / Atom
def _strip_html(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s or "")).strip()


def parse_feed(xml_text: str) -> list[dict]:
    root = ET.fromstring(xml_text)
    items = []
    for it in root.iter():
        tag = it.tag.split("}")[-1]
        if tag not in {"item", "entry"}:
            continue
        def get(*names):
            # Elements without children are falsy, so compare with None explicitly.
            for name in names:
                el = next((c for c in it if c.tag.split("}")[-1] == name), None)
                if el is not None:
                    return el
            return None

        link_el = get("link")
        link = (link_el.get("href") if link_el is not None and link_el.get("href") else (link_el.text if link_el is not None else "")) or ""
        summary = get("description", "summary", "content")
        guid = get("guid", "id")
        title = get("title")
        items.append({
            "id": (guid.text if guid is not None and guid.text else link).strip(),
            "title": _strip_html(title.text if title is not None else ""),
            "link": link.strip(),
            "summary": _strip_html(summary.text if summary is not None else "")[:1500],
        })
    return items


def feeds(state: State, urls: list[str], per_feed: int = 2) -> list[Candidate]:
    out = []
    for url in urls:
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r:
                items = parse_feed(r.read().decode("utf-8", "replace"))
        except Exception:
            continue
        n = 0
        for it in items:
            sid = f"feed:{it['id']}"
            if state.has_seen(sid) or not it["title"]:
                continue
            out.append(Candidate("feed", it["title"], it["summary"], it["link"] or None, [sid]))
            n += 1
            if n >= per_feed:
                break
    return out


# ---------------------------------------------------------------- evergreen
def evergreen(state: State, topics: list[str]) -> list[Candidate]:
    """Fallback topics you list in the config (tips, FAQs, how-tos), rotated in order."""
    if not topics:
        return []
    i = state.evergreen_index % len(topics)
    return [Candidate("evergreen", topics[i], "", ids=[f"evergreen:{i}:{state.evergreen_index}"])]


def gather(cfg: Config, state: State, repo_dir: str = ".") -> list[Candidate]:
    s = cfg.sources
    found: list[Candidate] = []
    if s.git:
        found += git_commits(state, repo_dir)
    if s.github:
        found += github_activity(state)
    for r in expand_repos(s.repos, _since(state)):
        found += repo_commits(state, r)
        found += github_activity(state, r)
    at_repo = lambda p: str(Path(repo_dir) / p) if p else None  # noqa: E731  (config paths are repo-relative)
    found += inbox(state, at_repo(s.inbox))
    found += linkedin_export(state, at_repo(s.linkedin_export))
    found += feeds(state, s.feeds)
    found += evergreen(state, s.evergreen)
    for c in found:
        c.priority = PRIORITY.get(c.kind, 20) * state.weight(c.kind)
    return sorted(found, key=lambda c: c.priority, reverse=True)
