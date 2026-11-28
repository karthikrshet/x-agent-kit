---
name: x-premium-longform
description: Write long-form X posts for Premium accounts (up to 25,000 characters) that hook in the first 280 characters and stay skimmable to the end. Use when the user has X Premium and wants a deep dive, tutorial, story, launch write-up or "one long post instead of a thread".
---

# X Premium Long-Form

Premium posts can run to 25,000 characters, but the feed shows only about the first 280 before "Show more". A long post wins on **dwell time** (+10 for 2+ minutes in X's 2023 weights) and replies, but only if people click "Show more".

## Structure

```
[HOOK: outcome, number or tension. 1-2 lines]
[PROMISE: what the reader gets: "Here's the exact setup:" / "5 lessons:"]
                                  ← the feed cuts around here (≈280 chars)
[CONTEXT: 1-3 lines. Why this matters, who it's for]

[SECTION 1: a short label line, then 1-3 lines or bullets]

[SECTION 2 …]

[TAKEAWAY: one line worth quoting]
[QUESTION: specific, easy to answer]
```

## Rules

1. **The fold:** read your first 280 characters alone. Do they make someone tap "Show more"? If not, rewrite them.
2. **Length:** 600-2,000 characters for most topics. 2,000-5,000 only for real tutorials or postmortems. Beyond that, suggest an X Article (Premium+) or a thread.
3. **Skimmability:** no paragraph over ~3 lines. A blank line between ideas. "•" bullets for lists, "1." for steps, a short label line per section. At most one emoji per section, as a marker, never decoration.
4. **Formatting:** X's composer supports bold and italic for Premium, but the API does not. When the post will be published by a tool, keep it plain and list suggested bold phrases under MANUAL FORMATTING. Never fake bold with Unicode letters.
5. **Links:** keep outbound links out of the post. Put them in the first reply.
6. **Specifics:** every section carries a concrete fact, number, command or example from the user's material. No filler.
7. **Long post or thread?** A long post suits one connected argument or story. A thread suits independent tips, each worth quoting on its own.

## Workflow

1. Gather the material and the single takeaway.
2. Draft with the structure above.
3. Run `x_format_post` with `tier: "premium"` and check its `preview`. That preview is what the feed shows.
4. Deliver the post package from `x-post-formatter` with FORMAT: long post.
5. Post only after approval. Set `X_ACCOUNT_TIER=premium` so length checks allow 25,000 characters.
