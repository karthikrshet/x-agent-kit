from datetime import datetime, timezone

from x_agent_kit import validate_queue, validate_text, validate_thread, weighted_length, validate_queue_file
from x_agent_kit.cli import main


def codes(issues):
    return {i.code for i in issues}


def test_weighted_length_matches_x():
    assert weighted_length("https://github.com/karthikrshet/x-agent-kit/blob/main/README.md") == 23
    assert weighted_length("🚀") == 2


def test_text_rules():
    assert validate_text("Shipping v1 today") == []
    assert "too-long" in codes(validate_text("x" * 300))
    assert "empty" in codes(validate_text("   "))
    assert "hashtags" in codes(validate_text("hi #a #b #c"))
    assert "spam-phrase" in codes(validate_text("Follow for follow!"))
    assert "all-caps" in codes(validate_text("THIS IS A VERY LOUD ANNOUNCEMENT TODAY"))
    assert validate_text("word " * 80, max_length=25000) == []


def test_thread_rules():
    issues = validate_thread("See https://x.y\n---\nsecond\n---\nsecond")
    assert {"link-first", "duplicate-post"} <= codes(issues)
    long = validate_thread("short\n---\n" + "word " * 80)
    assert any(i.code == "will-split" and i.level == "warning" for i in long)


def test_queue_valid():
    data = {"posts": [{"id": "a", "at": "2030-01-01T09:00:00+05:30", "text": "hello"}]}
    r = validate_queue(data)
    assert r.ok(strict=True) and r.checked == 1


def test_queue_errors():
    data = {
        "posts": [
            {"id": "a", "at": "nope", "text": "hello"},
            {"id": "a", "at": "2030-01-01T09:00:00Z", "text": "hello"},
            {"id": "bad id!", "at": "2030-01-01T09:00:00Z"},
            {"id": "c", "at": "2030-01-01T09:00:00Z", "text": "x", "status": "weird", "thread": "yes"},
        ]
    }
    c = codes(validate_queue(data).errors)
    assert {"bad-time", "duplicate-id", "duplicate-text", "bad-id", "missing-text", "bad-status", "bad-thread"} <= c


def test_queue_warnings():
    now = datetime(2030, 1, 10, tzinfo=timezone.utc)
    data = {
        "posts": [
            {"id": "naive", "at": "2030-01-11T09:00:00", "text": "no tz"},
            {"id": "old", "at": "2030-01-01T09:00:00Z", "text": "old one"},
            {"id": "p1", "at": "2030-01-12T09:00:00Z", "text": "one"},
            {"id": "p2", "at": "2030-01-12T09:05:00Z", "text": "two"},
            {"id": "nf", "at": "2030-01-13T09:00:00Z", "text": "a\n---\nb"},
            {"id": "done", "at": "2020-01-01T00:00:00Z", "text": "one", "status": "posted"},
        ]
    }
    r = validate_queue(data, now=now)
    assert not r.errors
    assert {"bad-time", "stale", "too-close", "missing-thread-flag"} <= codes(r.warnings)


def test_queue_file_and_cli(tmp_path, capsys):
    f = tmp_path / "x-queue.yaml"
    f.write_text("posts:\n  - id: a\n    at: 2030-01-01T09:00:00Z\n    text: hi\n  - id: a\n    at: 2030-01-02T09:00:00Z\n    text: yo\n")
    r = validate_queue_file(f)
    dup = [i for i in r.errors if i.code == "duplicate-id"][0]
    assert dup.line == 2
    assert main(["--format", "github", "queue", str(f)]) == 1
    assert "::error file=" in capsys.readouterr().out

    bad = tmp_path / "bad.yaml"
    bad.write_text("posts: [\n")
    assert "yaml" in codes(validate_queue_file(bad).errors)


def test_examples_are_valid():
    assert main(["queue", "examples/x-queue.yaml"]) == 0
    assert main(["thread", "examples/launch-thread.md"]) == 0
