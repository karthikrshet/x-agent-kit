---
name: x-viral-hooks
description: Write scroll-stopping first lines for X posts and threads using proven hook patterns adapted for developers and open source. Use when the user wants a better hook, opener, first tweet, or asks to make a post "more viral".
---

# X Viral Hooks

The first line decides whether anyone reads the rest. Generate options, then pick the strongest *honest* one.

## 12 hook patterns for builders

| Pattern | Template | Example |
|---|---|---|
| Outcome + number | I [result] in [time/with constraint] | I cut our CI time from 14 min to 3 with one cache key. |
| Before → after | [Old way] → [new way] | Copy-pasting changelogs into X → 10 lines of YAML that do it for me. |
| Mistake | I [did wrong thing] for [time]. Here's what fixed it: | I shipped 40 releases without announcing a single one. Fixed that today: |
| Contrarian | [Common belief] is wrong. | Likes don't grow your account. Replies do. Here's the data: |
| Curiosity gap | The [thing] nobody tells you about [topic] | The part of MCP servers nobody tells you about: error messages are your UI. |
| List promise | [N] [things] that [benefit] | 7 open-source tools that replaced paid SaaS in my stack: |
| Build in public | Day [N] of building [project]: | Day 30 of building x-agent-kit: first external contributor 🎉 |
| Teardown | I read [big source] so you don't have to. | I read X's open-sourced ranking code. 3 things that actually matter: |
| How-to | How to [result] (without [pain]) | How to auto-announce every GitHub release (without a SaaS): |
| Question | [Specific question your audience argues about]? | Monorepo or polyrepo for a 3-person team? |
| Proof | [Surprising real metric] | 1,000 stars in 9 days. No ads, no launch platform. What worked: |
| Story | [Moment of tension] | 2am. Production down. The fix was one line. |

## Process

1. Identify the **single most surprising true thing** in the content.
2. Write **5 hooks** from 5 different patterns. Keep each under ~100 characters and front-load the key word.
3. Kill any hook that:
   - overpromises what the post delivers (it drives "not interested" clicks, a heavy negative signal)
   - uses invented numbers
   - leans on a hype word (insane, game-changer, mind-blowing) instead of a fact
4. Rank the remaining hooks by specificity and tension, and explain the top pick in one line.
5. Check length with `x_count` or `x-validate text`.

## Rules

- Truth > virality. A hook is a promise the rest of the post must keep.
- Write for one specific reader (e.g. "a backend dev who maintains a small OSS lib"), not everyone.
- Pair with the x-algorithm-optimizer skill for the rest of the post.
