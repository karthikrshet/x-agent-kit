---
description: Write a finished, hooked X post for basic and Premium accounts from any idea, draft or file
argument-hint: "<idea, draft or file> [--tier basic|premium]"
---

Create X posts from: $ARGUMENTS

Use the `x-post-architect` agent. If the argument is a file path, read it first. If a tier is given, deliver only that tier's package; otherwise deliver both basic (280) and Premium (25,000). Check every version with `x_format_post`, show the post packages, and ask the user whether to **post now**, **schedule** (they give a time, then use `x_queue_add`) or **edit**. Do nothing else until they choose.
