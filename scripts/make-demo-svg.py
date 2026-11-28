"""Generate assets/demo.svg: a looping, self-contained animated SVG of the
x-agent-kit workflow (terminal -> validate -> approve -> feed) for the README.

GitHub plays CSS animations inside SVG images, so this works as an inline
"GIF" that stays sharp at any size. Run: python scripts/make-demo-svg.py
"""

from __future__ import annotations

from html import escape
from pathlib import Path

LOOP = 15.0  # seconds
FADE = 0.35
CSS: list[str] = []
BODY: list[str] = []
_n = 0


def pct(t: float) -> str:
    return f"{max(0.0, min(100.0, t / LOOP * 100)):.3f}%"


def uid(prefix: str) -> str:
    global _n
    _n += 1
    return f"{prefix}{_n}"


def show(a: float, b: float, dy: float = 10) -> str:
    """Class that fades/lifts in at a and fades out at b, every loop."""
    c = uid("s")
    CSS.append(
        f"@keyframes {c}{{0%,{pct(a)}{{opacity:0;transform:translateY({dy}px)}}"
        f"{pct(a + FADE)},{pct(b)}{{opacity:1;transform:translateY(0)}}"
        f"{pct(b + FADE)},100%{{opacity:0;transform:translateY(0)}}}}"
        f".{c}{{opacity:0;animation:{c} {LOOP}s infinite both}}"
    )
    return c


def slide(a: float, b: float, dx: float = -60) -> str:
    c = uid("l")
    CSS.append(
        f"@keyframes {c}{{0%,{pct(a)}{{opacity:0;transform:translateX({dx}px)}}"
        f"{pct(a + 0.5)},{pct(b)}{{opacity:1;transform:translateX(0)}}"
        f"{pct(b + FADE)},100%{{opacity:0;transform:translateX(0)}}}}"
        f".{c}{{opacity:0;animation:{c} {LOOP}s infinite both cubic-bezier(.2,.9,.3,1.2)}}"
    )
    return c


def typed(x: float, y: float, w: float, a: float, d: float, b: float) -> tuple[str, str]:
    """A clip that reveals text left to right from a to a+d (typing), hidden after b."""
    cid = uid("c")
    steps = max(4, int(w / 12))
    CSS.append(
        f"@keyframes {cid}a{{0%,{pct(a)}{{width:0}}{pct(a + d)},100%{{width:{w}px}}}}"
        f"#{cid} rect{{animation:{cid}a {LOOP}s infinite steps({steps}) both}}"
    )
    return f'<clipPath id="{cid}"><rect x="{x}" y="{y - 26}" height="36" width="0"/></clipPath>', cid


MONO = "font-family:'JetBrains Mono','SFMono-Regular',Menlo,Consolas,monospace"
SANS = "font-family:Inter,'Segoe UI',Helvetica,Arial,sans-serif"


def t(x, y, s, cls="", fill="#E7ECF0", size=20, weight=400, font=MONO, extra=""):
    return f'<text x="{x}" y="{y}" class="{cls}" style="{font};font-size:{size}px;font-weight:{weight};fill:{fill}" {extra}>{s}</text>'


defs: list[str] = []

# ---- frame -------------------------------------------------------------------
BODY.append('<rect width="1280" height="720" rx="24" fill="#0B0F14"/>')
BODY.append('<rect width="1280" height="720" rx="24" fill="url(#dots)"/>')
BODY.append('<rect width="1280" height="720" rx="24" fill="url(#glow)"/>')

# Step captions along the top.
for i, (label, a, b) in enumerate([
    ("1 · Agents draft posts from your repo", 0.0, 5.2),
    ("2 · Validate, then you approve", 5.4, 9.8),
    ("3 · Post now, schedule, or auto-announce", 10.0, 14.2),
]):
    BODY.append(t(640, 70, escape(label), show(a, b), size=32, weight=700, font=SANS, extra='text-anchor="middle"'))

# Terminal window.
BODY.append('<rect x="60" y="110" width="660" height="540" rx="18" fill="#151B23" stroke="#28313B" stroke-width="2"/>')
BODY.append('<path d="M60 168 H720" stroke="#28313B" stroke-width="2"/>')
BODY.append('<circle cx="92" cy="139" r="7" fill="#B07A22"/><circle cx="116" cy="139" r="7" fill="#3A434D"/><circle cx="140" cy="139" r="7" fill="#3A434D"/>')
BODY.append(t(170, 146, "my-lib — claude", fill="#8A939C", size=17))

BLUE, DIM, AMBER, INK = "#1D9BF0", "#8A939C", "#F5A623", "#E7ECF0"


def term_cmd(y, cmd, a, b, prompt="&gt; "):
    w = (len(cmd) + 2) * 12.2
    clip, cid = typed(88, y, w, a, len(cmd) / 30, b)
    defs.append(clip)
    cls = show(a - 0.3, b, dy=0)
    BODY.append(f'<g class="{cls}" clip-path="url(#{cid})">' + t(88, y, f'<tspan style="fill:{BLUE}">{prompt}</tspan>{escape(cmd)}') + "</g>")


def term_line(y, html, a, b):
    BODY.append(t(88, y, html, show(a, b)))


# Phase 1: agents.
term_cmd(210, "/x-agent-kit:thread README.md", 0.3, 5.2)
term_line(256, f'<tspan style="fill:{BLUE}">▸ growth-strategist</tspan>  <tspan style="fill:{DIM}">12 post angles</tspan>', 1.6, 5.2)
term_line(296, f'<tspan style="fill:{BLUE}">▸ x-viral-hooks</tspan>  <tspan style="fill:{DIM}">5 hooks, kept the best</tspan>', 2.1, 5.2)
term_line(336, f'<tspan style="fill:{BLUE}">▸ x-algorithm-optimizer</tspan>  <tspan style="fill:{DIM}">link last</tspan>', 2.6, 5.2)
term_line(376, f'<tspan style="fill:{BLUE}">▸ thread-editor</tspan>  <tspan style="fill:{DIM}">score 88/100</tspan>', 3.1, 5.2)
term_line(426, f'<tspan style="fill:{BLUE}">✓</tspan> draft ready for review', 3.7, 5.2)

# Phase 2: validate.
term_cmd(210, "x-validate thread launch.thread.md", 5.5, 9.8, prompt="$ ")
term_line(256, f'<tspan style="fill:{AMBER}">✗ post 1: link in first post</tspan>', 6.8, 9.8)
term_line(296, f'<tspan style="fill:{DIM}">↻ agent moved the link to the last post</tspan>', 7.3, 9.8)
term_line(336, f'<tspan style="fill:{BLUE}">✓ 0 errors · reach score 88/100</tspan>', 7.8, 9.8)

# Phase 3: ship.
term_cmd(210, "git tag v1.2.0 && git push --tags", 10.1, 14.2, prompt="$ ")
term_line(256, f'<tspan style="fill:{BLUE}">✓</tspan> release → auto-announced on X', 11.4, 14.2)
term_line(296, f'<tspan style="fill:{BLUE}">✓</tspan> x-queue.yaml → 2 posts scheduled', 12.0, 14.2)
term_line(336, f'<tspan style="fill:{BLUE}">✓</tspan> thread posted after your approval', 12.6, 14.2)


def card(x, y, w, h, who, line1, line2, cls, border="#28313B"):
    return (
        f'<g class="{cls}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="#1A222C" stroke="{border}" stroke-width="2"/>'
        f'<circle cx="{x + 44}" cy="{y + 44}" r="24" fill="#123047"/>'
        f'<path d="M{x + 34} {y + 34} l10 10 l-10 10 M{x + 48} {y + 56} h10" fill="none" stroke="{BLUE}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
        + t(x + 84, y + 40, f'<tspan style="font-weight:700">my-lib</tspan> <tspan style="fill:{DIM}">@mylib_dev</tspan>', size=18, font=SANS)
        + t(x + 84, y + 74, escape(line1), size=21, font=SANS)
        + t(x + 84, y + 102, escape(line2), size=21, font=SANS)
        + "</g>"
    )


# Right column, phases 1-2: the draft and the approve button.
BODY.append(t(762, 150, "Draft preview", show(1.5, 9.8), fill=DIM, size=18))
BODY.append(card(750, 170, 470, 140, "", "Shipped dark mode in v1.2.", "Which theme do you code in?", show(2.2, 9.8)))
score = show(4.0, 9.8)
BODY.append(f'<g class="{score}"><rect x="750" y="330" width="230" height="44" rx="22" fill="none" stroke="{AMBER}" stroke-width="2"/>' + t(865, 359, "Reach score 88/100", fill=AMBER, size=18, extra='text-anchor="middle"') + "</g>")
btn = show(6.0, 9.8)
press = uid("p")
CSS.append(
    f"@keyframes {press}{{0%,{pct(8.3)}{{transform:scale(1)}}{pct(8.45)}{{transform:scale(.95)}}{pct(8.7)},100%{{transform:scale(1)}}}}"
    f".{press}{{transform-origin:1095px 432px;animation:{press} {LOOP}s infinite both}}"
)
BODY.append(f'<g class="{btn}"><g class="{press}"><rect x="990" y="410" width="230" height="46" rx="23" fill="{BLUE}"/>' + t(1105, 440, "Approve &amp; post", fill="#0B0F14", size=19, weight=700, font=SANS, extra='text-anchor="middle"') + "</g></g>")
BODY.append(f'<g class="{btn}"><rect x="880" y="410" width="96" height="46" rx="23" fill="none" stroke="#28313B" stroke-width="2"/>' + t(928, 440, "Edit", size=19, weight=600, font=SANS, extra='text-anchor="middle"') + "</g>")
BODY.append(t(1105, 490, "✓ Approved", show(8.6, 9.8), fill=BLUE, size=18, extra='text-anchor="middle"'))
# Cursor travels to the button and clicks.
cur = uid("k")
CSS.append(
    f"@keyframes {cur}{{0%,{pct(6.8)}{{opacity:0;transform:translate(1180px,640px)}}{pct(7.1)}{{opacity:1;transform:translate(1180px,640px)}}"
    f"{pct(8.2)}{{opacity:1;transform:translate(1100px,432px)}}{pct(8.4)}{{transform:translate(1100px,432px) scale(.88)}}"
    f"{pct(8.6)},{pct(9.6)}{{opacity:1;transform:translate(1100px,432px)}}{pct(9.9)},100%{{opacity:0;transform:translate(1100px,432px)}}}}"
    f".{cur}{{opacity:0;animation:{cur} {LOOP}s infinite both ease-in-out}}"
)
BODY.append(f'<g class="{cur}"><path d="M0 0 L0 36 L9 28 L16 43 L22 40 L15 26 L28 26 Z" fill="#E7ECF0" stroke="#0B0F14" stroke-width="2.5" stroke-linejoin="round"/></g>')

# Right column, phase 3: the feed fills.
BODY.append(t(762, 150, "Your feed", show(10.1, 14.2), fill=DIM, size=18))
BODY.append(card(750, 170, 470, 132, "", "🚀 my-lib v1.2.0 is out!", "Dark mode and JSON export.", slide(12.2, 14.2), border=BLUE))
BODY.append(card(750, 322, 470, 132, "", "3 lessons from shipping v1.2,", "a short thread", slide(11.6, 14.2)))
BODY.append(card(750, 474, 470, 132, "", "Shipped dark mode in v1.2.", "Which theme do you code in?", slide(11.0, 14.2)))

# Footer.
BODY.append(t(640, 692, "x-agent-kit · works with Claude, Cursor, Copilot, Codex, Gemini, Kimi, Ollama · MIT", fill="#5C6670", size=17, font=SANS, extra='text-anchor="middle"'))

svg = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720" width="1280" height="720" role="img" '
    'aria-label="Animated demo: agents draft a post from your repo, the validator fixes it, you approve, and posts land in the feed">'
    "<defs>"
    '<pattern id="dots" width="30" height="30" patternUnits="userSpaceOnUse"><circle cx="15" cy="15" r="1.3" fill="#E7ECF0" fill-opacity=".1"/></pattern>'
    '<radialGradient id="glow" cx="0.2" cy="0.1" r="0.7"><stop offset="0" stop-color="#1D9BF0" stop-opacity=".22"/><stop offset="1" stop-color="#1D9BF0" stop-opacity="0"/></radialGradient>'
    + "".join(defs)
    + "</defs><style>"
    + "".join(CSS)
    + "@media (prefers-reduced-motion: reduce){*{animation-duration:0s!important}}"
    + "</style>"
    + "".join(BODY)
    + "</svg>"
)
out = Path(__file__).resolve().parent.parent / "assets" / "demo.svg"
out.write_text(svg, encoding="utf-8")
print(f"wrote {out} ({len(svg) // 1024} KB)")
