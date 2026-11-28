"""X API pay-per-use cost estimates for an x-agent-kit setup.

Prices are from docs.x.com/x-api/getting-started/pricing, checked 2026-11-28.
X changes them; override any of them in x-agent-kit.yml under `api_costs:`.
"""

from __future__ import annotations

from dataclasses import dataclass

PRICES_AS_OF = "2026-11-28"
PRICES_SOURCE = "https://docs.x.com/x-api/getting-started/pricing"

DEFAULT_PRICES = {
    "post_create": 0.015,  # Post: Create, per request
    "post_create_url": 0.200,  # Post: Create (with URL), per request
    "post_create_summoned": 0.010,  # a reply to someone who mentioned/quoted you
    "post_read": 0.005,  # Posts: Read, per post returned (search, lookups)
    "owned_read": 0.001,  # your own posts/mentions via your own app
}


@dataclass
class Estimate:
    lines: list[tuple[str, float, str]]

    @property
    def total(self) -> float:
        return sum(c for _, c, _ in self.lines)


def estimate(
    posts_per_day: float,
    link_share: float = 0.0,
    posts_per_item: float = 1.0,
    weekly_report: bool = True,
    research_posts_per_month: int = 0,
    replies_per_month: int = 0,
    prices: dict | None = None,
    days: int = 30,
) -> Estimate:
    """Monthly cost. `link_share` = fraction of items whose post contains a URL."""
    p = {**DEFAULT_PRICES, **(prices or {})}
    items = posts_per_day * days
    extra_thread_posts = items * max(0.0, posts_per_item - 1)
    lines = [
        (f"{items:.0f} posts without a link", items * (1 - link_share) * p["post_create"], f"${p['post_create']:.3f} each"),
        (f"{items * link_share:.0f} posts with a link", items * link_share * p["post_create_url"], f"${p['post_create_url']:.3f} each"),
    ]
    if extra_thread_posts:
        lines.append((f"{extra_thread_posts:.0f} extra thread posts", extra_thread_posts * p["post_create"], "replies to your own post"))
    if replies_per_month:
        lines.append((f"{replies_per_month} replies to people who mentioned you", replies_per_month * p["post_create_summoned"], f"${p['post_create_summoned']:.3f} each"))
    if weekly_report:
        reads = items * 4  # each post's metrics read in ~4 weekly reports at most; usually once
        lines.append(("weekly report metrics", items * p["post_read"], f"~1 read per post at ${p['post_read']:.3f}; up to {reads:.0f} if re-read"))
    if research_posts_per_month:
        lines.append((f"research: {research_posts_per_month} posts read", research_posts_per_month * p["post_read"], f"${p['post_read']:.3f} each"))
    return Estimate([(a, round(b, 2), c) for a, b, c in lines if b or "without" in a])


def render(e: Estimate, note: str = "") -> str:
    rows = "\n".join(f"| {a} | ${b:,.2f} | {c} |" for a, b, c in e.lines)
    tips = [
        "- A link makes a post cost about 13× more via the API: keep links for releases, or put them in your bio or pinned post.",
        "- Bluesky and LinkedIn cross-posting cost nothing on X's meter.",
        "- Templates or a local model (Ollama) avoid LLM costs entirely.",
    ]
    return (
        f"# Estimated X API cost per month\n\n| Item | Cost | Basis |\n|---|---:|---|\n{rows}\n| **Total** | **${e.total:,.2f}** | |\n\n"
        + (note + "\n\n" if note else "")
        + "\n".join(tips)
        + f"\n\n_Prices from {PRICES_SOURCE} as of {PRICES_AS_OF}. X changes them; check the Developer Console._"
    )
