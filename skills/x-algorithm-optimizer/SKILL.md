---
name: x-algorithm-optimizer
description: Score and rewrite X posts against the signals X's open-sourced ranking algorithm rewards (replies, author replies, profile clicks, dwell) and penalizes (mutes, reports, "not interested"). Use when the user asks how to get more reach, go viral, beat the algorithm, or optimize a draft.
---

# X Algorithm Optimizer

Ground advice in what X actually published, not growth-hacker folklore.

## What the algorithm rewards (published data)

In April 2023 Twitter open-sourced its "For You" ranking. The Heavy Ranker predicts the probability of each action and multiplies it by a weight. From the `twitter/the-algorithm-ml` README:

| Predicted action | Weight | vs a like |
|---|---:|---:|
| Reply that the **author engages with** | +75.0 | 150× |
| Reply | +13.5 | 27× |
| Profile click → like/reply | +12.0 | 24× |
| Click into conversation → reply/like | +11.0 | 22× |
| Click into conversation and stay 2+ min | +10.0 | 20× |
| Repost | +1.0 | 2× |
| Like | +0.5 | 1× |
| Negative feedback (mute, block, "show less") | −74.0 | −148× |
| Report | −369.0 | −738× |

X has changed its ranking since then (it now leans on a Grok-based model). Treat these as the clearest **public** guide, not a guarantee. The direction has stayed stable: **conversation beats passive consumption, and negative feedback is catastrophic.**

## Optimization checklist

Score a draft 0-2 on each item (max 20), then rewrite to raise the score:

1. **Hook** stops the scroll in the first line (number, outcome, tension, contrarian claim)
2. **Reply bait that isn't bait:** ends with a genuine question or an invitation to share experience
3. **Specificity:** concrete numbers, names, code, before/after
4. **Dwell:** a thread or a substantive single post worth reading for 10+ seconds
5. **Profile-click pull:** makes people curious about *who* wrote it (credibility line, project)
6. **Link placement:** no outbound link in the main post. Put it in the last thread post or a reply. Posts with external links are widely observed to get less reach
7. **Native media:** an image, GIF or short video of the actual thing (terminal, UI, chart)
8. **No negative-feedback triggers:** no rage bait, misleading claims, engagement bait ("RT if…"), or hashtag stuffing
9. **Timing:** posted when *the audience* is awake (check analytics; for Indian dev audiences, try 9-10am or 7-9pm IST)
10. **Follow-through plan:** the author will reply to early replies within the first hour, since author replies carry the 75× weight

Run `x-validate score "<post>"` (Python package) for an automatic heuristic score on items 1-3, 6 and 8.

## Output

- Score table (before → after)
- The rewritten post(s)
- A **first-hour plan**: which replies to expect and how to respond to keep the conversation going

Never promise virality. Never suggest buying engagement, engagement pods, follow-for-follow, or reply spam. All of these get accounts down-ranked or suspended.
