from x_agent_kit import score_post, score_thread
from x_agent_kit.cli import main


def test_strong_post_beats_weak_post():
    weak = score_post("Excited to share my new project!!! #ai #ml #dev https://x.y")
    strong = score_post("I cut our CI from 14 min to 3 with one cache key. What's the slowest step in yours?")
    assert strong.total > weak.total + 30
    assert strong.grade in {"A", "B"}
    assert any("question" in t for t in weak.tips) or weak.breakdown["conversation"] < 20


def test_engagement_bait_is_penalized():
    s = score_post("Follow for follow, RT to win a prize")
    assert s.breakdown["safety"] <= 3


def test_thread_link_first_is_flagged():
    s = score_thread("Read this https://x.y\n---\nsecond point\n---\nthird")
    assert any("first post" in t for t in s.tips)


def test_score_cli_json(capsys):
    assert main(["--format", "json", "score", "I shipped 3 releases this week. Which feature should be next?"]) == 0
    assert '"total"' in capsys.readouterr().out
