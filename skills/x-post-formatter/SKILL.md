---
name: x-post-formatter
description: Turn any idea, draft or source into a fully formatted, ready-to-paste X post package for the user's account tier (basic 280 or Premium 25,000), with hook options, first reply, media and timing. Use whenever the user wants a finished post, asks "format this for X", or mentions X Premium.
---

# X Post Formatter

Deliver a **post package** the user can paste and publish, shaped for their account tier.

## 1. Know the tier

Ask once if unknown, then remember it for the conversation. The MCP server's tier comes from `X_ACCOUNT_TIER`.

| | Basic | Premium |
|---|---|---|
| Per post | 280 weighted characters (URL = 23, emoji = 2) | up to 25,000 characters |
| Feed view | whole post | first ~280 characters, then "Show more" |
| Longer content | thread of 4-8 posts | one long post (600-2,000 ideal) or a thread |
| Bold/italic | no | in X's composer only. The API publishes plain text |

## 2. Pick the format

- **Single post:** one idea. Hook → one concrete detail → question. Aim for under ~240 characters.
- **Thread (basic, or Premium when each point stands alone):** one idea per post, every post quotable alone, link in the last post, takeaway + CTA at the end.
- **Long post (Premium):** the first 280 characters are the hook *plus* a promise ("Here's the setup:"). Then short paragraphs (1-3 lines), blank lines between them, "•" bullets or "1." steps, at most one emoji per section. End with a question.

## 3. Write, then check

1. Write 3 hooks from different patterns (see `x-viral-hooks`) and pick the strongest honest one.
2. Draft the post in the chosen format.
3. Call `x_format_post` with the text and tier. Fix every `error` and `warning`; consider each `tip`.
4. Optionally run `x-validate score "<post>" --tier <tier>` for a reach score.

## 4. Deliver the package

```
TIER: basic | premium
FORMAT: single | thread (N posts) | long post
HOOK OPTIONS:
1. …
2. …
3. …
POST:
<final text; thread posts separated by a line containing only --->
FIRST REPLY: <link + one line of context, if there's a link>
MEDIA: <image/GIF/video idea + alt text>
MANUAL FORMATTING: <Premium: phrases to bold in X's composer, if any>
HASHTAGS: <0-2>
BEST TIME: <weekday 9-10am or 7-9pm in the audience's timezone>
WHY IT WORKS: <2-3 bullets: which ranking signals it targets>
```

## Rules

- Never invent numbers, users, quotes or results. Ask for missing facts.
- No Unicode "𝗯𝗼𝗹𝗱" letters: screen readers can't read them and search can't find them.
- No engagement bait, no hashtag stuffing, no hype words.
- Publish only after the user approves the exact text (`x_post`, `x_post_thread`, or `x_queue_add`).
