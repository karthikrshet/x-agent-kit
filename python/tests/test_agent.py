import sys
import types

from x_agent_kit import agent


class _Block:
    type = "text"

    def __init__(self, text):
        self.text = text


def test_agent_feeds_validator_errors_back(monkeypatch):
    replies = iter([
        "Check https://example.com first\n---\nSame\n---\nSame",  # link-first + duplicate
        "I built a thing that saves 2 hours a week.\n---\nHere is how it works.\n---\nTry it: https://example.com",
    ])
    calls = []

    class FakeMessages:
        def create(self, **kw):
            calls.append(kw["messages"])
            return types.SimpleNamespace(content=[_Block(next(replies))])

    fake = types.SimpleNamespace(Anthropic=lambda: types.SimpleNamespace(messages=FakeMessages()))
    monkeypatch.setitem(sys.modules, "anthropic", fake)

    thread, issues = agent.draft("source text", "launch", model="test-model")
    assert len(calls) == 2
    assert "validator found problems" in calls[1][-1]["content"]
    assert thread.endswith("https://example.com")
    assert not [i for i in issues if i.level == "error"]
