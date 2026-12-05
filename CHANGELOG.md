# Changelog

All notable changes to this project are documented here. Format: [Keep a Changelog](https://keepachangelog.com), versioning: [SemVer](https://semver.org).

## [Unreleased]

### Added
- Autopilot `mode: manual`: a daily GitHub issue with the posts to copy into X yourself, so no X API credits are needed
- Autopilot `sources.repos`: post about releases, merged PRs, good first issues and conventional commits from more GitHub repos (`owner/name`, or `owner/*` for every public repo pushed this week)

### Changed
- This repo's own autopilot now drafts up to 8 posts a day from all of karthikrshet's public repos, in manual mode

## [1.0.0] - 2026-11-28

First stable release. The GitHub Action is available as `karthikrshet/x-agent-kit@v1`.

### Added
- **Daily autopilot** (`x-autopilot init|plan|run`, Action `mode: autopilot`): gathers commits, releases, merged PRs, good first issues, inbox notes, LinkedIn exports, RSS/Atom feeds and evergreen tips; writes with any LLM or templates; validates and scores; schedules into daily slots; `auto` or `review` (PR) mode; never reuses material
- **Weekly report** (`x-report`, Action `mode: report`): engagement by post and content kind, optional GitHub issue, and learned weights that steer the autopilot
- **Cross-posting** to Bluesky and LinkedIn via `also:` on queue items, MCP `x_queue_add` and CLI `--also`
- `/autopilot` slash command, `docs/autopilot.md`, `examples/workflows/autopilot.yml`; this repo dogfoods the autopilot (off until `X_AUTOPILOT=on`)
- The scheduled-posts workflow runs every 15 minutes for on-time posting
- **Basic and Premium tiers** everywhere (`X_ACCOUNT_TIER`, `--tier`, autopilot `tier:`): 280-character posts and threads, or long posts up to 25,000 characters with a fold-aware hook check
- **Growth know-how for any model:** 7 MCP prompts (`x_viral_post`, `x_thread`, `x_premium_long_post`, `x_rewrite`, `x_repurpose_linkedin`, `x_reply`, `x_system_prompt`), skills served as MCP resources, `prompts/x-growth-system-prompt.md` for chat apps, and the bridge sends the playbook to every model
- `x_format_post` MCP tool: tier-aware formatting plus ranking checks (hook, question, link placement, hashtags, bait, Unicode bold, skimmability)
- Skills `x-post-formatter` and `x-premium-longform`, agents `x-post-architect` and `x-ab-tester`, and the `/post` command
- **Niche research** (`x-research`): classifies posts from the X API or pasted text by hook pattern, format and signals, and shows which patterns perform; `x-researcher` agent and `x-niche-research` skill
- **No-API mode:** manual metrics (`x-report --manual`), pasted research, review-mode posting
- **Account profile** (`account:` in x-agent-kit.yml) used by every writer, and **brand-safety banned words** (`banned_words`, `--ban-file`, `X_BANNED_WORDS`)
- **Cost estimator** (`x-autopilot cost`) and `docs/x-api-facts.md`: pay-per-use prices, summoned-reply limits and workarounds, all sourced and dated
- Threads that X stops partway now report the posted URLs and the remaining posts to paste
- `x_quote` and `x_dm_cta` MCP prompts and the `x-dm-funnel` skill (drafts only)

### Changed
- Dependencies: TypeScript 7, Vitest 5, zod 4, @types/node 26, actions/checkout v7, actions/setup-node v7, anthropic ≥2.14, openai ≥3.59, PyYAML ≥6.0.4, setuptools ≥84.2.1 (build)
- CI runs the test suite on Node 22 and a dependency-free runtime smoke test of the bundled server and CLI on Node 18, 20 and 24

### Fixed
- Python validator works with setuptools releases that no longer ship `pkg_resources`, on Python 3.10 to 3.13

## [0.2.0] - 2026-11-28 (unreleased milestone)

### Added
- **Python package** `x-agent-kit`: `x-validate` linter (posts, threads, `x-queue.yaml`) with text/JSON/GitHub-annotation output, `x-validate score` algorithm-aware reach score, and `x-draft` drafting agent with validator-in-the-loop self-correction
- `x-draft` and `integrations/llm_bridge.py` work with Claude, OpenAI, Kimi, DeepSeek, Gemini, Groq, Mistral, OpenRouter, Together, Ollama and LM Studio
- **5 agents**: growth strategist, thread editor, community manager, launch coordinator, compliance reviewer
- **4 slash commands**: `/thread`, `/announce`, `/plan-week`, `/launch`
- **4 new skills**: x-algorithm-optimizer, x-viral-hooks, x-repurpose, x-profile-optimizer (9 total)
- **Claude Code plugin + marketplace**: one-command install with secure key prompts
- Zero-install bundled MCP server and CLI in `server/`
- Function-calling tool schemas (`integrations/tools.*.json`) and 14 integration guides
- GitHub Action `validate` mode with inline PR annotations; pre-commit hooks
- `AGENTS.md`, Code of Conduct, security policy, issue forms, PR template, Dependabot, CodeQL
- CI matrix: Node 18/20/22, Python 3.10-3.13, generated-file freshness check, MCP end-to-end tests

### Changed
- GitHub Action runs the bundled CLI (no `npm ci` on every run)

### Fixed
- Thread splitter no longer breaks sentences at dots inside URLs

## [0.1.0] - 2026-11-28

### Added
- MCP server with 12 X tools, CLI, YAML post queue, release-post formatter, GitHub Action (`release`, `queue`, `post`), 5 Claude Skills

[1.0.0]: https://github.com/karthikrshet/x-agent-kit/releases/tag/v1.0.0
