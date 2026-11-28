---
name: x-thread-writer
description: Turn a blog post, README, changelog, or rough notes into a high-signal X (Twitter) thread. Use when the user asks for a thread, tweetstorm, or "post this on X".
---

# X Thread Writer

Write threads developers actually read: one idea per post, concrete, no fluff.

## Process

1. **Find the one-sentence takeaway.** If you can't state it, ask the user what the reader should walk away with.
2. **Hook (post 1).** Lead with the outcome, a number, or a surprising claim. No "🧵 A thread:" openers and no "Here's why 👇" with nothing behind it.
   - Good: `I replaced 3 SaaS tools with a 200-line MCP server. Here's the setup:`
   - Bad: `Excited to share something I've been working on!`
3. **Body (posts 2..n-1).** One point per post. Prefer specifics: commands, numbers, before/after. Code goes in short inline snippets or a screenshot note: `[image: terminal output]`.
4. **Close (last post).** Link + clear call to action (star the repo, try it, reply with feedback). Put the main link in the **last** post, not the first.
5. **Length.** 4–8 posts is the sweet spot. Cut anything that doesn't earn its place.

## Style rules

- Max 1–2 hashtags in the whole thread, and only if they're real communities (#buildinpublic, #opensource).
- Max 1 emoji per post, and only if it helps scanning.
- Write in the user's voice. Plain words. No "game-changer", "revolutionize", "unlock", "dive in".
- Never invent metrics, users, or quotes. If a number would help and you don't have it, ask.

## Tools (x-agent-kit MCP server)

1. Draft the thread, separating posts with a line containing only `---`.
2. Call `x_preview_thread` to check every post fits X's weighted limit.
3. **Show the preview to the user and wait for explicit approval.**
4. Only then call `x_post_thread` with the approved `posts` array, or `x_queue_add` with `thread: true` to schedule it.

Without the MCP server, output the thread as numbered posts so the user can paste them.
