---
name: x-analytics-review
description: Review how the user's recent X posts performed and recommend what to post more or less of. Use when the user asks "how did my posts do", "what's working on X", or wants a weekly X report.
---

# X Analytics Review

Turn raw post metrics into 3 decisions for next week.

## Process

1. **Get post IDs.** From URLs the user gives you, the `urls` field of posted items in `x-queue.yaml` (`x_queue_list`), or `x_search_recent` with `from:<username>`.
2. **Fetch metrics** with `x_metrics` (likes, reposts, replies, quotes, bookmarks, and impressions where the API tier returns them).
3. **Compute** per post:
   - engagement = likes + reposts×2 + replies×3 + quotes×3 + bookmarks×2
   - engagement rate = engagement ÷ impressions (when impressions are available)
4. **Group** by post type (progress, lesson, how-to, launch, question) and by hook style. Compare medians, not single outliers. Say so plainly when the sample is too small (fewer than ~8 posts) to conclude anything.
5. **Report** in this shape:
   - Top 3 posts and *why* they likely worked (hook, specificity, timing, visual)
   - Bottom 3 and what to change
   - **3 concrete actions for next week** (e.g. "Post 2 how-to snippets. Your code posts got 3× the bookmarks.")
6. Offer to draft next week's posts with the x-content-calendar skill.

## Rules

- Never fabricate numbers. If the API didn't return a metric, say it's unavailable.
- Correlation ≠ causation. Phrase findings as "likely" and "worth testing".
