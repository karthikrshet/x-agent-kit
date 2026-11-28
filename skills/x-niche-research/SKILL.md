---
name: x-niche-research
description: Research what works in the user's niche on X (hook patterns, formats, lengths, links, question endings) from search results, their own posts, or posts they paste, and turn it into a posting plan. Use when the user asks "what should I post", "what works in my niche", or wants to study successful accounts.
---

# X Niche Research

Find the patterns that perform for a specific audience, then post more of them. Use data, not hunches.

## Collect posts (pick what's available)

| Source | How | Cost |
|---|---|---|
| X search | `x_search_recent` with a query like `"mcp server" -is:retweet lang:en min_faves:20` (or `x-research --search "…"`) | $0.005 per post read |
| Your own posts | the queue's posted items, or `x_metrics` on your post IDs | owned reads, $0.001 |
| No API | ask the user to paste 10-30 posts they admire into a file, separated by `---`, with a metrics line under each: `likes: 120 replies: 14` | free |

Aim for 20+ posts with metrics. Don't research accounts to copy them. Look for **patterns**.

## Analyze

Run `x-research <file>` (Python package), or classify by hand:

- **Hook pattern:** question, how-to, list, mistake, contrarian, before→after, result, story, announcement, statement
- **Format:** single, thread, long post · **Length:** short / medium / long
- **Signals:** link in post? ends with a question? number in the first line? line breaks?

Compare each pattern's median engagement with the overall median (the "lift"). Ignore patterns seen fewer than 2-3 times.

## Turn it into a plan

1. The **top 3 patterns** with lift above 1.15×, each as "do this": e.g. "Lead with a before→after number (1.8× median, 6 posts)".
2. **One thing to stop:** the weakest pattern, if the user uses it often.
3. **5 post ideas** that apply the winning patterns to the user's own projects and facts. Hand them to `x-post-formatter` for finished packages.
4. **One experiment** for the next two weeks (use the `x-ab-tester` agent).

## Rules

- Never copy other people's posts or phrasing. Learn the pattern, write your own.
- Small samples are hints. Say how many posts each conclusion rests on.
- Never scrape. Use the API, the user's own data, or what the user pastes.
