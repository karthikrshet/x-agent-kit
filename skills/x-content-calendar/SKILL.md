---
name: x-content-calendar
description: Plan and schedule a week or month of build-in-public X posts for an open-source project or indie product. Use when the user asks for a content plan, posting schedule, or "help me post consistently on X".
---

# X Content Calendar

Consistency beats virality. Build a realistic plan the user will actually keep, then schedule it.

## Process

1. **Ask (only what you don't know):** the project, the audience (devs? founders? students?), their timezone, and how often they can post (default: 3–5 per week).
2. **Mix post types** across the week:
   - **Progress:** what shipped, with a screenshot or GIF note
   - **Lesson:** a mistake or insight from building it
   - **How-to:** one concrete tip or snippet from the project
   - **Behind the scenes:** a decision, a trade-off, or numbers (stars, users), only if real
   - **Community:** a question to the audience, or a shout-out to a contributor
3. **Draft every post in full**, not just topics. Each must stand alone and fit (check with `x_count`).
4. **Pick times** in the audience's timezone. For Indian dev audiences, ~9–10am and ~7–9pm IST on weekdays. For US audiences, ~8–10am ET. Spread posts out, never more than 2 per day.
5. **Show the calendar** as a table (date, time, type, post) and let the user edit it.
6. **Schedule** the approved posts with `x_queue_add` (ISO times with offset, e.g. `2026-12-01T09:30:00+05:30`). Remind them to commit `x-queue.yaml` so the scheduled GitHub Action publishes posts when they're due.

## Rules

- Don't invent achievements, metrics or testimonials.
- Vary openings. No two posts in a week should start the same way.
- Leave 1–2 open slots per week for real-time news and replies.
