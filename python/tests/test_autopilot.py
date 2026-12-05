import json
import subprocess
import types
from datetime import datetime, timezone
from pathlib import Path

import pytest
import yaml

from x_agent_kit.autopilot import load_config, run
from x_agent_kit.autopilot.config import Config, Sources
from x_agent_kit.autopilot.scheduler import free_slots
from x_agent_kit.autopilot.sources import Candidate, linkedin_export, parse_feed
from x_agent_kit.autopilot.state import State, load_state
from x_agent_kit.autopilot.writer import template_post, write
from x_agent_kit.validator import validate_queue_file

NOW = datetime(2026, 12, 1, 2, 0, tzinfo=timezone.utc)  # 07:30 in Kolkata


def git(repo, *args):
    subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", *args], check=True, capture_output=True)


@pytest.fixture
def repo(tmp_path):
    git(tmp_path, "init", "-q")
    for msg in ["feat: add dark mode toggle", "fix(cli): handle empty config", "chore: bump deps", "feat: secret thing [no-x]"]:
        git(tmp_path, "commit", "-q", "--allow-empty", "-m", msg)
    (tmp_path / "content" / "inbox").mkdir(parents=True)
    (tmp_path / "content" / "inbox" / "talk.md").write_text(
        "# I gave my first talk on MCP servers\nThe biggest lesson: error messages are your UI, because the model reads them.\n"
    )
    return tmp_path


def cfg(**kw) -> Config:
    c = Config(timezone="Asia/Kolkata", post_times=["09:30", "19:00"], project="my-lib", sources=Sources(github=False, inbox="content/inbox"))
    for k, v in kw.items():
        setattr(c, k, v)
    return c


def test_config_loads_and_validates(tmp_path):
    (tmp_path / "x-agent-kit.yml").write_text("autopilot:\n  mode: auto\n  timezone: Asia/Kolkata\n  post_times: ['08:00', '20:00']\n  sources:\n    feeds: [https://example.com/feed]\n")
    c = load_config(tmp_path / "x-agent-kit.yml")
    assert c.mode == "auto" and c.sources.feeds == ["https://example.com/feed"] and not c.validate()
    bad = Config(mode="yolo", timezone="Mars/Base", post_times=["25:00"], posts_per_day=3, also=["myspace"])
    assert len(bad.validate()) == 5


def test_slots_respect_time_gap_and_daily_cap():
    c = cfg()
    assert [s.strftime("%H:%M") for s in free_slots(c, {"posts": []}, NOW)] == ["09:30", "19:00"]
    busy = {"posts": [{"at": "2026-12-01T09:45:00+05:30", "text": "x"}]}
    assert [s.strftime("%H:%M") for s in free_slots(c, busy, NOW)] == ["19:00"]
    late = datetime(2026, 12, 1, 15, 0, tzinfo=timezone.utc)  # 20:30 local: today is over
    assert [s.strftime("%d %H:%M") for s in free_slots(c, {"posts": []}, late)] == ["02 09:30", "02 19:00"]


def test_run_schedules_real_activity_and_remembers(repo):
    c = cfg(mode="auto")
    res = run(c, str(repo), now=NOW, llm=None)
    assert [s["source"] for s in res.scheduled] == ["commits", "inbox"]
    text = res.scheduled[0]["text"]
    assert "dark mode" in text and "empty config" in text and "bump deps" not in text and "secret" not in text
    q = yaml.safe_load((repo / "x-queue.yaml").read_text())
    assert len(q["posts"]) == 2 and q["posts"][0]["at"].startswith("2026-12-01T09:30")
    assert validate_queue_file(repo / "x-queue.yaml").ok()
    # Second run the same day: the day is full, nothing is reused.
    res2 = run(c, str(repo), now=NOW, llm=None)
    assert not res2.scheduled and "no free slots" in res2.skipped[0]
    # Next day: the same commits and note are not posted again.
    state = load_state(repo / ".x-agent-kit/state.json")
    assert any(s.startswith("commit:") for s in state.seen) and any(s.startswith("inbox:") for s in state.seen)
    res3 = run(c, str(repo), now=datetime(2026, 12, 2, 2, 0, tzinfo=timezone.utc), llm=None)
    assert not [s for s in res3.scheduled if s["source"] in {"commits", "inbox"}]


def test_plan_writes_nothing(repo):
    run(cfg(), str(repo), now=NOW, llm=None, dry_run=True)
    assert not (repo / "x-queue.yaml").exists() and not (repo / ".x-agent-kit").exists()


def test_cross_post_targets_are_added(repo):
    res = run(cfg(also=["bluesky", "linkedin"]), str(repo), now=NOW, llm=None)
    assert res.scheduled[0]["also"] == ["bluesky", "linkedin"]


def test_evergreen_rotates_when_nothing_else(tmp_path):
    git(tmp_path, "init", "-q")
    c = cfg(posts_per_day=1, sources=Sources(git=False, github=False, inbox=None, evergreen=["Tip one: run x-validate before you push.", "Tip two: put links in the last post."]))
    r1 = run(c, str(tmp_path), now=NOW, llm=None)
    r2 = run(c, str(tmp_path), now=datetime(2026, 12, 2, 2, 0, tzinfo=timezone.utc), llm=None)
    assert r1.scheduled[0]["text"].startswith("Tip one") and r2.scheduled[0]["text"].startswith("Tip two")


def test_llm_writer_fixes_errors_then_falls_back(repo):
    replies = iter([
        json.dumps({"format": "single", "posts": ["x" * 400]}),  # too long
        json.dumps({"format": "single", "posts": ["Dark mode just landed in my-lib: one flag, --theme dark. Which theme do you code in?"]}),
    ])
    calls = []
    llm = types.SimpleNamespace(chat=lambda system, messages: (calls.append(messages), next(replies))[1])
    d = write(Candidate("commits", "Shipped", "- add dark mode toggle"), cfg(), "my-lib", llm)
    assert d.writer == "llm" and d.text.startswith("Dark mode") and len(calls) == 2
    assert "Fix these" in calls[1][-1]["content"]

    broken = types.SimpleNamespace(chat=lambda s, m: "not json and " + "y" * 500)
    d2 = write(Candidate("commits", "Shipped", "- add dark mode toggle"), cfg(), "my-lib", broken)
    assert d2.writer == "template"


def test_templates_fit_and_never_invent():
    c = cfg(link="https://github.com/me/my-lib")
    rel = template_post(Candidate("release", "v1.2.0 released", "## What's Changed\n* Add JSON export by @a in https://github.com/o/r/pull/1\n* chore: deps\n* Fix Windows paths (#2)", "https://github.com/o/r/releases/tag/v1.2.0"), c, "my-lib")
    assert "v1.2.0 is out" in rel and "JSON export" in rel and "chore" not in rel and rel.endswith("v1.2.0")
    long = template_post(Candidate("linkedin", "Big lesson", "Sentence. " * 80), c, "my-lib")
    assert len(long) < 400


def test_linkedin_export_and_feed_parsing(tmp_path):
    csv_path = tmp_path / "Shares.csv"
    csv_path.write_text('Date,ShareLink,ShareCommentary,SharedUrl,MediaUrl,Visibility\n'
                        '2026-11-20 10:00:00,https://linkedin.com/p/1,"I spent a weekend building an MCP server for my job search, and it cut my token usage by 85%. Here is how it works.",,,"MEMBER_NETWORK"\n'
                        '2026-11-21 10:00:00,https://linkedin.com/p/2,"short",,,"MEMBER_NETWORK"\n', encoding="utf-8")
    items = linkedin_export(State(), str(csv_path))
    assert len(items) == 1 and "85%" in items[0].body and items[0].ids == ["linkedin:https://linkedin.com/p/1"]

    rss = "<rss><channel><item><title>Building MCP servers</title><link>https://dev.to/a</link><guid>g1</guid><description>&lt;p&gt;Lessons&lt;/p&gt;</description></item></channel></rss>"
    atom = '<feed xmlns="http://www.w3.org/2005/Atom"><entry><id>e1</id><title>Atom post</title><link href="https://blog/x"/><summary>Hi</summary></entry></feed>'
    assert parse_feed(rss)[0] == {"id": "g1", "title": "Building MCP servers", "link": "https://dev.to/a", "summary": "Lessons"}
    assert parse_feed(atom)[0]["link"] == "https://blog/x"


def test_other_repos_are_expanded_and_prefixed(monkeypatch):
    from x_agent_kit.autopilot import sources

    recent = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    calls = []

    def fake_get(url):
        calls.append(url)
        if "/users/me/repos" in url:
            return [
                {"full_name": "me/app", "pushed_at": recent},
                {"full_name": "me/old", "pushed_at": "2020-01-01T00:00:00Z"},
                {"full_name": "me/fork", "pushed_at": recent, "fork": True},
                {"full_name": "me/here", "pushed_at": recent},
            ]
        if "/repos/me/app/commits?" in url:
            return [{"sha": "abc123def4567890", "parents": [{}], "commit": {"message": "feat: offline mode"}},
                    {"sha": "fff", "parents": [{}], "commit": {"message": "chore: deps"}}]
        if "/repos/me/app/pulls" in url:
            return [{"number": 7, "title": "Add CSV export", "merged_at": recent, "user": {"login": "pal"}, "html_url": "https://github.com/me/app/pull/7"}]
        return []

    monkeypatch.setenv("GITHUB_REPOSITORY", "me/here")
    monkeypatch.setattr(sources, "_gh_get", fake_get)
    state = State()
    repos = sources.expand_repos(["me/*", "me/app"], sources._since(state))
    assert repos == ["me/app"]
    found = sources.repo_commits(state, "me/app") + sources.github_activity(state, "me/app")
    assert [c.kind for c in found] == ["commits", "pr"]
    assert all(c.project == "app" for c in found)
    assert found[0].ids == ["me/app#commit:abc123def456"] and "offline mode" in found[0].body
    assert found[1].ids == ["me/app#pr:7"]


def test_manual_mode_drafts_without_queueing(repo):
    from x_agent_kit.autopilot.runner import summary_markdown

    res = run(cfg(mode="manual"), str(repo), now=NOW, llm=None)
    assert res.scheduled
    queue_file = repo / "x-queue.yaml"
    posts = (yaml.safe_load(queue_file.read_text()) or {}).get("posts") if queue_file.exists() else []
    assert not posts
    assert load_state(repo / ".x-agent-kit" / "state.json").seen
    md = summary_markdown(res)
    assert "Copy each post" in md and "```" in md
    again = run(cfg(mode="manual"), str(repo), now=NOW, llm=None)
    assert not any(s["source"] in {"commits", "inbox"} for s in again.scheduled)
