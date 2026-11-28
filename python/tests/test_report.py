from datetime import datetime, timezone

from x_agent_kit.autopilot.report import collect, learn, render

NOW = datetime(2026, 12, 8, tzinfo=timezone.utc)


def queue():
    def p(i, kind, day):
        return {"id": f"p{i}", "at": f"2026-12-0{day}T09:30:00+05:30", "status": "posted", "source": kind,
                "text": f"post {i}", "urls": [f"https://x.com/me/status/{1000 + i}"]}
    return {"posts": [p(1, "release", 2), p(2, "release", 3), p(3, "evergreen", 4), p(4, "evergreen", 5),
                      p(5, "inbox", 6), {"id": "old", "at": "2026-11-01T09:00:00Z", "status": "posted", "urls": ["https://x.com/me/status/1"]},
                      {"id": "pending", "at": "2026-12-09T09:00:00Z", "status": "pending", "text": "x"}]}


def fake(ids):
    m = {"1001": 40, "1002": 30, "1003": 2, "1004": 1, "1005": 10}
    return {i: {"like_count": m[i], "reply_count": m[i] // 10, "retweet_count": 0} for i in ids}


def test_collect_scores_recent_posted_items_only():
    stats = collect(queue(), 7, NOW, fake)
    assert sorted(s.id for s in stats) == ["1001", "1002", "1003", "1004", "1005"]
    top = max(stats, key=lambda s: s.engagement)
    assert top.id == "1001" and top.engagement == 40 + 3 * 4


def test_learning_boosts_winners_and_bounds_weights():
    stats = collect(queue(), 7, NOW, fake)
    w = learn(stats, {})
    assert w["release"] > 1.0 > w["evergreen"]
    assert 0.5 <= min(w.values()) and max(w.values()) <= 2.0
    md = render(stats, {}, w, 7)
    assert "release" in md and "↑" in md and "Top posts" in md


def test_too_little_data_changes_nothing():
    stats = collect({"posts": queue()["posts"][:2]}, 7, NOW, fake)
    assert learn(stats, {"release": 1.2}) == {"release": 1.2}
