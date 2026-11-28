---
description: Prepare a full multi-platform launch (X, HN, Reddit, LinkedIn, Product Hunt) for this project
argument-hint: "[launch date] [timezone]"
---

Run the `x-launch-coordinator` agent for this repository. Launch details: $ARGUMENTS

Start with the readiness check and stop to report blockers before drafting anything. After the user approves the assets, schedule the X posts in `x-queue.yaml` and run the `x-compliance-reviewer` agent on the result.
