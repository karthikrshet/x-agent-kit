import json
import types

from x_agent_kit import validate_text
from x_agent_kit.autopilot.config import load_config
from x_agent_kit.autopilot.report import from_manual_csv, learn
from x_agent_kit.autopilot.sources import Candidate
from x_agent_kit.autopilot.writer import write
from x_agent_kit.cli import main


def test_banned_words_block_posts(tmp_path):
    assert any(i.code == "banned-word" for i in validate_text("This is a guaranteed win", banned=["guaranteed"]))
    assert not validate_text("This is a guaranteeing test", banned=["guaranteed"])  # whole words only
    ban = tmp_path / "ban.txt"
    ban.write_text("# brand safety\ncrypto\n")
    assert main(["--ban-file", str(ban), "text", "Our crypto launch"]) == 1


def test_account_profile_and_banned_words_reach_the_writer(tmp_path):
    (tmp_path / "x-agent-kit.yml").write_text(
        "account:\n  niche: developer tools\n  audience: backend developers\n  avoid: [politics]\n"
        "autopilot:\n  timezone: UTC\n  banned_words: [hustle]\n"
    )
    cfg = load_config(tmp_path / "x-agent-kit.yml")
    assert cfg.account.audience == "backend developers" and cfg.banned_words == ["hustle"]
    seen = {}

    def chat(system, messages):
        seen["system"] = system
        return json.dumps({"format": "single", "posts": ["Shipped dark mode in my-lib: one flag, --theme dark. Which theme do you use?"]})

    write(Candidate("commits", "Shipped", "- dark mode"), cfg, "my-lib", types.SimpleNamespace(chat=chat))
    assert "backend developers" in seen["system"] and "politics" in seen["system"] and "hustle" in seen["system"]


def test_manual_metrics_csv(tmp_path):
    f = tmp_path / "m.csv"
    f.write_text("url,kind,likes,replies,reposts,impressions\n"
                 "https://x.com/me/status/11,release,50,10,3,4000\n"
                 "https://x.com/me/status/12,release,40,8,2,3000\n"
                 "https://x.com/me/status/13,evergreen,2,0,0,300\n"
                 "https://x.com/me/status/14,evergreen,1,0,0,\n")
    stats = from_manual_csv(f)
    assert stats[0].id == "11" and stats[0].engagement == 50 + 30 + 6 and stats[3].impressions is None
    w = learn(stats, {})
    assert w["release"] > 1 > w["evergreen"]


def test_cost_estimate_reflects_link_premium(capsys):
    from x_agent_kit.costs import estimate, render
    plain = estimate(2, link_share=0.0, weekly_report=False)
    links = estimate(2, link_share=1.0, weekly_report=False)
    assert round(plain.total, 2) == 0.90  # 60 posts × $0.015
    assert round(links.total, 2) == 12.00  # 60 posts × $0.20
    assert "13×" in render(links)
