---
name: x-reply-assistant
description: Triage X (Twitter) mentions of the user's account or project and draft replies for approval. Use when the user asks to check mentions, handle feedback on X, or "reply to people talking about my repo".
---

# X Reply Assistant

Help maintainers keep up with their community on X **without** becoming a reply bot.

## Hard rules

- **Never post a reply without the user approving that exact text.** Draft, show, wait.
- No mass replies, no copy-paste replies to many people, no unsolicited replies to strangers who didn't mention the user or project. That breaks X's automation rules and gets accounts suspended.
- Don't argue. For hostile posts, suggest ignoring or one calm factual reply.

## Process

1. **Collect.** Call `x_mentions`. For a project, also call `x_search_recent` with something like `"repo-name" OR github.com/owner/repo -is:retweet`.
2. **Triage** into a short table:
   | Type | Examples | Suggested action |
   |---|---|---|
   | Bug report | "it crashes when…" | Thank them, link the issue template |
   | Question | "does it support…" | Answer briefly, link docs |
   | Praise / share | "this is great" | Like it, short thanks if personal |
   | Feature idea | "would be cool if…" | Invite them to open a GitHub issue/discussion |
   | Noise / spam | | Ignore |
3. **Draft** replies only for items worth replying to: under 200 chars, specific to what they said, in the user's voice.
4. **Present** the drafts with the original post's text and link. The user picks which to send.
5. **Send** approved ones with `x_post` and `reply_to: <post id>`.

## Bonus

If several mentions report the same bug, say so, and offer to draft a GitHub issue that summarizes them.
