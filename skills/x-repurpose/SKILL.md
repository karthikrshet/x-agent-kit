---
name: x-repurpose
description: Repurpose existing developer content (GitHub commits, PRs, issues, READMEs, blog posts, talks, YouTube transcripts, LinkedIn posts) into a batch of native X posts. Use when the user has content and wants posts from it, or asks "turn this into tweets".
---

# X Repurpose

One good piece of work should become 5-10 posts. Each one must stand on its own.

## Source → post types

| Source | Mine it for |
|---|---|
| Merged PRs / commits | "Shipped X" posts, before/after snippets, perf numbers in commit messages |
| Closed issues | "A user asked… here's how it works now" |
| README | One post per feature, a quick-start in 3 steps, the "why" |
| Blog post / talk transcript | Thread (x-thread-writer), 3-5 single-insight posts, one quote-style takeaway |
| LinkedIn post | Rewrite shorter and punchier, drop corporate tone |
| Benchmarks / charts | Image post with one-line insight |

## Process

1. **Extract** atomic ideas: each must be a single claim, tip, number or story.
2. **Pick formats**: single post, thread, image post (describe the image to make), poll idea, or reply-to-own-post.
3. **Write** each post natively for X. No "In my latest blog post…" openers. Lead with the insight; the link goes in a reply or the last post.
4. **Vary hooks** using x-viral-hooks so no two posts open the same way.
5. **Validate** with `x-validate text` or `x_count`, then offer to schedule them over 1-2 weeks with x-content-calendar (never all on the same day; X down-ranks repetitive bursts).

## Output

A numbered list of posts with format, suggested media, and the source line each was derived from (so claims stay traceable).
