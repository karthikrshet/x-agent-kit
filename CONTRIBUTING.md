# Contributing

Thanks for helping make x-agent-kit better! 🙌 All contributions are welcome: code, docs, skills, integration guides, bug reports.

## Setup

```bash
git clone https://github.com/karthikrshet/x-agent-kit && cd x-agent-kit
npm ci
pip install -e ".[dev]"
```

## Before you open a PR

```bash
npm run typecheck && npm test        # TypeScript + MCP end-to-end tests
python -m pytest -q                  # Python validator, scoring, agent
npm run bundle                       # if you changed src/ (CI checks server/ is fresh)
npm run export-tools                 # if you changed a tool's schema
```

Test against X only with `X_DRY_RUN=true` first. Never commit keys or `.env`.

## Ways to contribute

| Area | Where | Ideas |
|---|---|---|
| Skills | `skills/<name>/SKILL.md` | x-launch-day, x-polls, x-spaces-prep |
| Agents | `agents/<name>.md` | weekly-report agent, competitor-watch agent |
| Integrations | `integrations/<tool>.md` | Aider, JetBrains AI, Amazon Bedrock, Qwen |
| Core | `src/` | media uploads, polls, Bluesky/LinkedIn/Mastodon adapters |
| Validator | `python/x_agent_kit/` | more lint rules, better scoring signals |

Good first issues are labeled [`good first issue`](https://github.com/karthikrshet/x-agent-kit/labels/good%20first%20issue).

## Ground rules

- Stay within X's automation rules. PRs adding mass follow/like/DM or auto-reply-to-strangers features won't be merged.
- Anything that posts must respect dry-run mode and length validation, and have a test.
- Use conventional commits: `feat:`, `fix:`, `docs:`, `test:`, `ci:`, `chore:`.
- By contributing, you agree your work is licensed under the [MIT License](LICENSE).
