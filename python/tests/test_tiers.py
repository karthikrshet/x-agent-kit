import json
import types

from x_agent_kit import score_post
from x_agent_kit.autopilot.config import Config, Sources
from x_agent_kit.autopilot.sources import Candidate
from x_agent_kit.autopilot.writer import write
from x_agent_kit.cli import main

LONG = "I cut our CI from 14 minutes to 3. Here's the setup:\n\n" + "\n\n".join(
    f"• Step {i}: a concrete change with a measurable effect on build time." for i in range(1, 15)
) + "\n\nWhat's the slowest step in your pipeline?"


def test_validator_tier_limits(capsys):
    assert main(["text", LONG]) == 1  # basic: too long
    assert main(["--tier", "premium", "text", LONG]) == 0
    assert "/25000" in capsys.readouterr().out


def test_premium_scoring_rewards_skimmable_structure():
    wall = "A long explanation without any breaks at all. " * 30
    structured = score_post(LONG, tier="premium")
    flat = score_post(wall, tier="premium")
    assert structured.total > flat.total
    assert any("skimm" in t for t in flat.tips)


def test_autopilot_premium_asks_for_long_posts_and_accepts_them():
    seen = {}

    def chat(system, messages):
        seen["system"] = system
        return json.dumps({"format": "long", "posts": [LONG]})

    cfg = Config(tier="premium", timezone="UTC", sources=Sources())
    assert cfg.max_length == 25_000
    d = write(Candidate("release", "v2.0 released", "- faster CI"), cfg, "my-lib", types.SimpleNamespace(chat=chat))
    assert "PREMIUM" in seen["system"] and d.writer == "llm" and len(d.posts) == 1
    assert len(d.posts[0]) > 280


def test_invalid_tier_is_reported():
    assert any("tier" in e for e in Config(tier="gold").validate())
