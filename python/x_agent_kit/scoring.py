"""Heuristic reach score for X posts, aligned with the signals in X's
open-sourced 2023 ranking (replies and conversation up, negative feedback down).

This is a writing aid, not a prediction: real reach depends on audience,
timing and the account's history.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from .validator import HASHTAG, SPAM_PHRASES, URL, split_explicit, weighted_length

HYPE = {"insane", "game-changer", "game changer", "mind-blowing", "revolutionary", "revolutionize", "unlock", "crazy"}
WEAK_OPENERS = ("so ", "just ", "i wanted to", "excited to", "thrilled to", "check out", "new blog post", "in my latest")
CTA = re.compile(r"\?\s*$|\b(what do you think|reply with|tell me|which one|how do you|what's your)\b", re.I)


@dataclass
class Score:
    total: int  # 0-100
    grade: str
    breakdown: dict[str, int] = field(default_factory=dict)
    tips: list[str] = field(default_factory=list)


def _grade(n: int) -> str:
    return "A" if n >= 85 else "B" if n >= 70 else "C" if n >= 55 else "D" if n >= 40 else "F"


def score_post(text: str, is_thread_start: bool = False, tier: str = "basic") -> Score:
    """Score one post (or the first post of a thread) from 0-100."""
    t = text.strip()
    first_line = t.splitlines()[0] if t else ""
    lower = t.lower()
    b: dict[str, int] = {}
    tips: list[str] = []

    # Hook (25): specific, short first line, no weak opener.
    hook = 10
    if re.search(r"\d", first_line):
        hook += 7
    if len(first_line) <= 110:
        hook += 4
    else:
        tips.append("Shorten the first line to under ~110 characters.")
    if first_line.lower().startswith(WEAK_OPENERS):
        hook -= 8
        tips.append("Drop the weak opener ('Excited to…', 'Check out…') and lead with the outcome.")
    if re.search(r"(→|->|\bvs\.?\b|\binstead of\b|\bwithout\b)", first_line, re.I):
        hook += 4
    b["hook"] = max(0, min(25, hook))
    if b["hook"] < 15:
        tips.append("Add a concrete number, outcome or contrast to the hook.")

    # Conversation (20): invites replies (13.5x / 75x signals).
    conv = 8
    if CTA.search(t):
        conv += 12
    else:
        tips.append("End with a genuine question to invite replies, which X weights far above likes.")
    b["conversation"] = conv

    # Specificity (20): numbers, code, named things.
    spec = 6
    spec += min(8, 3 * len(re.findall(r"\d+(?:[.,]\d+)?\s*(?:%|x|×|ms|s|min|k|m|stars|users)?", t)))
    if "`" in t or re.search(r"\b(npm|pip|git|docker|curl)\b", t):
        spec += 4
    if any(h in lower for h in HYPE):
        spec -= 6
        tips.append("Replace hype words with a fact.")
    b["specificity"] = max(0, min(20, spec))

    # Reach hygiene (20): link placement, hashtags.
    hyg = 20
    if URL.search(t) and not is_thread_start:
        hyg -= 6
        tips.append("External links tend to reduce reach. Move the link to a reply or the last thread post.")
    elif URL.search(t) and is_thread_start:
        hyg -= 10
        tips.append("Don't put the link in the first post of a thread.")
    tags = len(HASHTAG.findall(t))
    if tags > 2:
        hyg -= 4 * (tags - 2)
        tips.append("Use at most 1-2 relevant hashtags.")
    b["hygiene"] = max(0, hyg)

    # Safety (15): negative-feedback triggers (-74x / -369x).
    safety = 15
    if any(p in lower for p in SPAM_PHRASES):
        safety -= 12
        tips.append("Remove engagement-bait phrases; they trigger 'not interested' and reports.")
    if re.search(r"!{3,}", t):
        safety -= 3
    b["safety"] = max(0, safety)

    # Premium long posts: the feed shows ~280 characters before "Show more", and they get skimmed.
    if tier == "premium" and weighted_length(t) > 280:
        paras = [p for p in re.split(r"\n\s*\n", t) if p.strip()]
        if any(len(p) > 420 for p in paras):
            b["hygiene"] = max(0, b["hygiene"] - 4)
            tips.append("Break paragraphs over ~3 lines: long posts are skimmed.")
        if weighted_length(t) > 600 and len(paras) < 3:
            b["hygiene"] = max(0, b["hygiene"] - 4)
            tips.append("Add blank lines between ideas so the long post is skimmable.")
        fold = t[:280]
        if not re.search(r"[:.!?]", fold):
            tips.append("Readers see ~280 characters before 'Show more': land the hook and promise there.")

    # Length sanity.
    if weighted_length(t) < 40:
        tips.append("Very short posts rarely earn dwell time. Add one specific detail.")

    total = sum(b.values())
    return Score(total=total, grade=_grade(total), breakdown=b, tips=tips)


def score_thread(text: str) -> Score:
    """Score a thread mostly on its first post, plus structure."""
    posts = split_explicit(text)
    if not posts:
        return Score(0, "F", {}, ["Thread is empty."])
    s = score_post(posts[0], is_thread_start=len(posts) > 1)
    if len(posts) > 1:
        last = posts[-1]
        if not URL.search(last) and URL.search(" ".join(posts)):
            s.tips.append("Put the main link in the last post.")
        if not CTA.search(last) and not CTA.search(posts[0]):
            s.tips.append("End the thread with a question or clear call to action.")
        if len(posts) > 10:
            s.tips.append("Consider trimming to 4-8 posts.")
    return s
