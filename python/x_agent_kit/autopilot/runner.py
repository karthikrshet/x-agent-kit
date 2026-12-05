"""The daily autopilot: gather → write → validate → schedule → (auto) post.

  x-autopilot init            create x-agent-kit.yml and content/inbox/
  x-autopilot plan            preview today's posts (writes nothing)
  x-autopilot run             add today's posts to x-queue.yaml and update the state file
  x-autopilot cost            estimate the monthly X API cost of this configuration

In `auto` mode the scheduled-posts workflow publishes them at their times. In `review`
mode the autopilot workflow opens a pull request instead, and merging it is the approval.
In `manual` mode nothing is queued: the workflow opens an issue with the day's posts for
you to copy into X yourself (no X API needed), and the state still records what was used.
"""

from __future__ import annotations

import argparse
import os
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from .config import Config, load_config
from .scheduler import free_slots, load_queue, save_queue
from .sources import gather
from .state import load_state, save_state, text_hash
from .writer import Draft, make_llm, write


@dataclass
class Result:
    mode: str
    scheduled: list[dict] = field(default_factory=list)
    skipped: list[str] = field(default_factory=list)
    slots: int = 0
    writer: str = "template"


def project_name(cfg: Config, repo_dir: str) -> str:
    if cfg.project:
        return cfg.project
    repo = os.environ.get("GITHUB_REPOSITORY")
    return repo.split("/")[-1] if repo else Path(repo_dir).resolve().name


def run(cfg: Config, repo_dir: str = ".", now: datetime | None = None, dry_run: bool = False, llm="auto") -> Result:
    errors = cfg.validate()
    if errors:
        raise SystemExit("Invalid x-agent-kit.yml:\n- " + "\n- ".join(errors))
    now = now or datetime.now(timezone.utc)
    root = Path(repo_dir)
    state = load_state(root / cfg.state_file)
    queue = load_queue(root / cfg.queue_file)
    res = Result(cfg.mode)
    if not cfg.enabled:
        res.skipped.append("autopilot.enabled is false")
        return res

    slots = free_slots(cfg, queue, now)
    res.slots = len(slots)
    if not slots:
        res.skipped.append("no free slots today (queue already full)")
        return res

    client = make_llm(cfg) if llm == "auto" else llm
    res.writer = "llm" if client else "template"
    project = project_name(cfg, repo_dir)
    queued = {text_hash(p.get("text", "")) for p in queue["posts"]}
    drafts: list[Draft] = []
    for cand in gather(cfg, state, repo_dir):
        if len(drafts) >= len(slots):
            break
        d = write(cand, cfg, cand.project or project, client)
        if d is None:
            res.skipped.append(f"{cand.kind}: {cand.title[:60]} (no valid draft)")
            continue
        if state.has_text(d.text) or text_hash(d.text) in queued:
            res.skipped.append(f"{cand.kind}: {cand.title[:60]} (duplicate)")
            continue
        drafts.append(d)
        queued.add(text_hash(d.text))

    for slot, d in zip(slots, drafts):
        item = {"id": f"ap-{slot:%Y%m%d-%H%M}", "at": slot.isoformat(), "text": d.text, "status": "pending", "source": d.candidate.kind}
        if d.thread:
            item["thread"] = True
        if cfg.also:
            item["also"] = list(cfg.also)
        if cfg.mode != "manual":
            queue["posts"].append(item)
        res.scheduled.append({**item, "score": d.score, "writer": d.writer})
        for sid in d.candidate.ids:
            state.mark_seen(sid)
        state.add_text(d.text)
        if d.candidate.kind == "evergreen":
            state.evergreen_index += 1

    state.last_run = now.isoformat()
    if not dry_run:
        save_queue(root / cfg.queue_file, queue)
        save_state(root / cfg.state_file, state)
    return res


def summary_markdown(res: Result) -> str:
    lines = [f"## 🤖 x-agent-kit autopilot ({res.mode} mode, {res.writer} writer)", ""]
    if not res.scheduled:
        lines.append("No posts scheduled today.")
    if res.scheduled and res.mode == "manual":
        lines += ["Copy each post into X at (or near) its time. Long-press a block to copy it on mobile.", ""]
    for it in res.scheduled:
        body = it["text"].replace("\n---\n", "\n\n— next post —\n\n")
        when = it["at"][11:16] if res.mode == "manual" else it["at"]
        lines += [f"### {when} · {it['source']} · reach score {it['score']}/100", "", "```", body, "```", ""]
    if res.skipped:
        lines += ["<details><summary>Skipped</summary>", ""] + [f"- {s}" for s in res.skipped] + ["", "</details>"]
    return "\n".join(lines)


STARTER = """# x-agent-kit configuration. Docs: https://github.com/karthikrshet/x-agent-kit/blob/main/docs/autopilot.md
account:                  # who you are on X: every writer uses this to stay on-brand
  niche: "open-source developer tools"
  audience: "developers who build with AI"
  offer: "try the project and star it on GitHub"
  goals: ["GitHub stars", "contributors"]
  topics: ["releases", "lessons learned", "how-tos"]
  avoid: ["politics"]
autopilot:
  enabled: true
  mode: review            # review: open a PR with the day's drafts · auto: post without asking
  timezone: Asia/Kolkata  # any IANA timezone
  tier: basic             # basic (280 per post) or premium (long posts up to 25,000)
  posts_per_day: 2
  post_times: ["09:30", "19:00"]
  min_score: 55           # drafts below this reach score are rewritten or dropped
  banned_words: []        # brand safety: never post these
  voice: "friendly, specific, developer to developer"
  # link: https://github.com/you/your-project
  # also: [bluesky, linkedin]   # cross-post (needs their secrets)
  sources:
    git: true             # feat/fix/perf commits (add [no-x] to a commit to skip it)
    github: true          # releases, merged PRs, good first issues
    inbox: content/inbox  # drop .md notes here: ideas, wins, LinkedIn drafts
    # linkedin_export: content/linkedin/Shares.csv
    # feeds: ["https://dev.to/feed/your-name"]
    evergreen:
      - "One tip about your project that saves users time"
  llm:
    provider: anthropic   # anthropic, openai, kimi, deepseek, gemini, groq, mistral, openrouter, ollama…
    # model: claude-sonnet-5-5
"""


def init(repo_dir: str) -> None:
    root = Path(repo_dir)
    cfg = root / "x-agent-kit.yml"
    if cfg.exists():
        print(f"{cfg} already exists; leaving it as is.")
    else:
        cfg.write_text(STARTER, encoding="utf-8")
        print(f"Created {cfg}")
    inbox = root / "content" / "inbox"
    inbox.mkdir(parents=True, exist_ok=True)
    readme = inbox / "README.md"
    if not readme.exists():
        readme.write_text("Drop notes here (.md or .txt): a win, a lesson, a LinkedIn post, talk notes.\nThe autopilot turns each one into an X post once. The first line is the title.\n", encoding="utf-8")
        print(f"Created {readme}")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="x-autopilot", description="Daily X autopilot for your project.")
    p.add_argument("command", choices=["init", "plan", "run", "cost"])
    p.add_argument("--config", default="x-agent-kit.yml")
    p.add_argument("--repo", default=".")
    p.add_argument("--no-llm", action="store_true", help="Use templates only")
    a = p.parse_args(argv)

    if a.command == "init":
        init(a.repo)
        return 0
    cfg = load_config(Path(a.repo) / a.config)
    if a.command == "cost":
        from ..costs import estimate, render

        # Templates add the project link to releases/feeds; assume ~1 in 4 posts carries a URL when a link is set.
        share = 0.25 if cfg.link else 0.1
        e = estimate(cfg.posts_per_day, link_share=share, posts_per_item=1.3 if cfg.tier == "basic" else 1.0, prices=cfg.api_costs)
        print(render(e, f"Assumes {cfg.posts_per_day} posts/day, ~{int(share * 100)}% with a link, tier {cfg.tier}."))
        return 0
    res = run(cfg, a.repo, dry_run=a.command == "plan", llm=None if a.no_llm else "auto")
    md = summary_markdown(res)
    print(md)
    if os.environ.get("RUNNER_TEMP") and a.command == "run":
        Path(os.environ["RUNNER_TEMP"], "x-autopilot.md").write_text(md + "\n", encoding="utf-8")
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(md + "\n")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(f"mode={res.mode}\nscheduled={len(res.scheduled)}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
