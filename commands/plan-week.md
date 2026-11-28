---
description: Plan and schedule a week of build-in-public X posts for this repo
argument-hint: "[posts per week] [timezone]"
---

Plan a week of X posts for this project. Preferences: $ARGUMENTS

1. Run the `x-growth-strategist` agent on the current repo to get angles.
2. Use the `x-content-calendar` skill to draft every post in full, mixing formats and applying `x-algorithm-optimizer`.
3. Show the calendar as a table and let the user edit it.
4. After approval, add each post with `x_queue_add`, then run `x-validate queue x-queue.yaml` if available.
5. Tell the user to commit `x-queue.yaml`. The scheduled workflow publishes posts when they're due.
