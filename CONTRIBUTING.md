# Contributing

Thanks for helping make x-agent-kit better! 🙌 All contributions are welcome: code, docs, skills, integration guides, bug reports.

## Rules for a pull request

These rules are the same for everyone.

1. **Comment on the issue first,** and start when it is assigned to you. So two people do not do the same work.
2. **Star this repository first.** Pull requests are merged only after the star. The star does not decide if a change is good enough: every one is reviewed by the same rules.
3. **Please follow the author,** [karthikrshet](https://github.com/karthikrshet), to see new projects and updates. That is a request, not a condition.
4. **One subject per pull request,** with a test. Run the checks yourself before you send it.
5. **Reply to the review.** A pull request without a reply for 30 days can be closed. You can open it again.
6. **AI tools are fine,** but read and test what you send. You answer for it.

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
