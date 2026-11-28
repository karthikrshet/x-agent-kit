# Contributing

Thanks for helping out! 🙌

1. Fork the repo and create a branch: `git checkout -b feat/my-idea`
2. `npm install`, make your change, and add a test in `src/*.test.ts`
3. Make sure `npm run typecheck && npm test` pass
4. Test against X with `X_DRY_RUN=true` first. Never commit real keys.
5. Open a PR describing what changed and why

## Good first issues

- Media upload support (`x_post` with images)
- `--at "tomorrow 9am"` natural-language times in the CLI
- Bluesky / LinkedIn / Mastodon adapters behind the same interface
- More skills (e.g. `x-launch-day` for Product Hunt / Show HN coordination)

## Ground rules

- Keep it within X's automation rules. PRs adding mass follow/like/DM or auto-reply-to-strangers features won't be merged.
- New MCP tools that post must respect dry-run mode and length validation.
