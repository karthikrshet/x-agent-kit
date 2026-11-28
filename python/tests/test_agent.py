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


def test_openai_compatible_provider(monkeypatch):
    seen = {}

    class FakeOpenAI:
        def __init__(self, base_url, api_key):
            seen["base_url"], seen["api_key"] = base_url, api_key
            self.chat = types.SimpleNamespace(completions=self)

        def create(self, **kw):
            seen["model"] = kw["model"]
            assert kw["messages"][0]["role"] == "system"
            msg = types.SimpleNamespace(content="I shipped a thing.\n---\nTry it: https://example.com")
            return types.SimpleNamespace(choices=[types.SimpleNamespace(message=msg)])

    monkeypatch.setitem(sys.modules, "openai", types.SimpleNamespace(OpenAI=FakeOpenAI))
    monkeypatch.setenv("MOONSHOT_API_KEY", "k")
    llm = agent.LLM("kimi", "kimi-test")
    thread, _ = agent.draft("src", "goal", model="kimi-test", llm=llm)
    assert seen == {"base_url": "https://api.moonshot.ai/v1", "api_key": "k", "model": "kimi-test"}
    assert thread.endswith("https://example.com")
