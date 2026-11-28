---
description: Set up the daily X autopilot for this repo (config, workflows, secrets checklist)
argument-hint: "[auto|review] [timezone] [posts per day]"
---

Set up x-agent-kit's daily autopilot for this repository. Preferences: $ARGUMENTS

1. If `x-agent-kit.yml` doesn't exist, create it from the starter in `docs/autopilot.md`. Ask only for what you can't infer: timezone, posts per day (default 2), times, and **mode**. Recommend `review` (drafts arrive as a PR) for the first week, then `auto`.
2. Fill `voice`, `project` and `link` from the README and git remote. Add 3-5 `evergreen` topics drawn from the README's real features (never invented claims).
3. Copy `examples/workflows/autopilot.yml` and `examples/workflows/scheduled-posts.yml` into `.github/workflows/`.
4. Run `x-autopilot plan` (install with `pip install git+https://github.com/karthikrshet/x-agent-kit` if needed) and show the preview.
5. Give the user a secrets checklist: `X_API_KEY`, `X_API_SECRET`, `X_ACCESS_TOKEN`, `X_ACCESS_SECRET` (required); `LLM_API_KEY` (optional, else templates); `X_BEARER_TOKEN` (weekly report); Bluesky/LinkedIn secrets only if they set `also`.
6. Remind them: the autopilot never invents facts. It needs real material (commits, releases, inbox notes, a LinkedIn export, feeds).
