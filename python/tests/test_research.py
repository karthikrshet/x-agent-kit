import json

from x_agent_kit.research import analyze, from_api_json, from_pasted, hook_of, main, render


def test_hook_classifier():
    assert hook_of("How to cut CI time in half") == "how-to"
    assert hook_of("7 tools I use every day") == "list"
    assert hook_of("Which database would you pick?") == "question"
    assert hook_of("I cut our CI from 14 min to 3") == "before-after"
    assert hook_of("Introducing v2 of my-lib") == "announcement"
    assert hook_of("The weather is nice") == "statement"


def test_pasted_posts_with_metrics():
    posts = from_pasted("How to ship faster\nlikes: 1.2k  replies: 40\n---\nJust a thought\nlikes: 3\n---\nNo metrics here")
    assert posts[0].likes == 1200 and posts[0].replies == 40 and posts[0].has_metrics
    assert posts[1].likes == 3 and not posts[2].has_metrics


def test_analysis_finds_what_performs(capsys):
    data = {"data": [
        {"text": f"How to do thing {i}?", "public_metrics": {"like_count": 100, "reply_count": 20}} for i in range(4)
    ] + [
        {"text": f"Random statement {i}", "public_metrics": {"like_count": 5, "reply_count": 0}} for i in range(4)
    ]}
    r = analyze(from_api_json(data))
    assert r["measured"] == 8 and r["findings"][0]["lift"] > 1
    assert "Try next" in render(r)


def test_cli_reads_json_file(tmp_path, capsys):
    f = tmp_path / "p.json"
    f.write_text(json.dumps([{"text": "7 tips for MCP servers", "public_metrics": {"like_count": 9}}]))
    assert main([str(f)]) == 0
    assert "list" in capsys.readouterr().out
