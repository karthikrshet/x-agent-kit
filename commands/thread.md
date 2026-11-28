---
description: Turn a file or topic into a validated X thread, preview it, and post or schedule after approval
argument-hint: "<file or topic> [--schedule <ISO time>]"
---

Create an X thread from: $ARGUMENTS

1. If the argument is a file path, read it. Otherwise treat it as a topic and gather context from the current repo.
2. Draft with the `x-thread-writer` skill, using `x-viral-hooks` for the opening.
3. Hand the draft to the `x-thread-editor` agent for a tightening pass.
4. Call `x_preview_thread` and show the final posts with their lengths.
5. Ask the user: **post now**, **schedule** (they give a time, then use `x_queue_add` with `thread: true`), or **edit**. Do nothing else until they choose.
