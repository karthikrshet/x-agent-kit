# x-agent-kit

**Open-source X (Twitter) automation for builders.** Let Claude draft and post your threads, auto-announce every GitHub release, and schedule posts from a YAML file in your repo.

[![CI](https://github.com/karthikrshet/x-agent-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/karthikrshet/x-agent-kit/actions/workflows/ci.yml)
![License: MIT](https://img.shields.io/badge/license-MIT-black)

| Piece | What it does |
|---|---|
| 🧠 **MCP server** | 12 tools so Claude Desktop, Claude Code, Cursor or any MCP client can preview, post, schedule and analyze X posts |
| 🧩 **Claude Skills** | Thread writer, release announcer, reply assistant, content calendar, analytics review |
| 🚀 **GitHub Action** | `uses: karthikrshet/x-agent-kit@v1` posts every release to X with highlights from your notes |
| 🗓️ **Git-based queue** | Schedule posts in `x-queue.yaml`. A cron workflow publishes them and commits the status back |
| ⌨️ **CLI** | `x-agent-kit post / thread / preview / queue / release` |

Built-in safeguards: **dry-run mode** everywhere, X-accurate weighted character counting (URLs = 23, emoji = 2), and skills that **always show a preview and wait for your approval** before anything is posted.

---

## 1. Get X API credentials

1. Create a project and app at [developer.x.com](https://developer.x.com).
2. In **User authentication settings**, set app permissions to **Read and write**.
3. Under **Keys and tokens**, copy the **API Key and Secret**, then generate an **Access Token and Secret**. Generate (or regenerate) the access token *after* switching to Read and write, or posting fails with 403.

```bash
cp .env.example .env   # fill in the four X_* values
```

> Posting and reading through the X API needs a developer account, and some endpoints (search, mentions, metrics) depend on your API plan. Check X's current pricing.

## 2. Use it from Claude (MCP server)

```bash
git clone https://github.com/karthikrshet/x-agent-kit && cd x-agent-kit
npm install && npm run build
```

**Claude Code**

```bash
claude mcp add x-agent-kit \
  -e X_API_KEY=... -e X_API_SECRET=... -e X_ACCESS_TOKEN=... -e X_ACCESS_SECRET=... \
  -- node /absolute/path/to/x-agent-kit/dist/mcp.js
```

**Claude Desktop / Cursor** (`claude_desktop_config.json` / `.cursor/mcp.json`)

```json
{
  "mcpServers": {
    "x-agent-kit": {
      "command": "node",
      "args": ["/absolute/path/to/x-agent-kit/dist/mcp.js"],
      "env": {
        "X_API_KEY": "...",
        "X_API_SECRET": "...",
        "X_ACCESS_TOKEN": "...",
        "X_ACCESS_SECRET": "...",
        "X_DRY_RUN": "true"
      }
    }
  }
}
```

Start with `X_DRY_RUN=true`, then remove it when you're happy.

### Tools

| Tool | Description |
|---|---|
| `x_whoami` | Authenticated account |
| `x_count` | Weighted length check |
| `x_preview_thread` | Split text into posts **without posting** (`---` forces a break) |
| `x_post` | Post, reply (`reply_to`) or quote (`quote`) |
| `x_post_thread` | Post a thread from `posts[]` or auto-split `text` |
| `x_delete` | Delete a post |
| `x_search_recent` | Search the last 7 days |
| `x_mentions` | Your recent mentions |
| `x_metrics` | Public metrics for post IDs |
| `x_queue_add` / `x_queue_list` | Schedule posts in `x-queue.yaml` |
| `x_release_post` | Draft an announcement from release notes |

### Try saying

- *"Turn my README into a 6-post launch thread and show me the preview."*
- *"Announce v1.2.0 from CHANGELOG.md and schedule it for Monday 9:30am IST."*
- *"Check my mentions and draft replies to the bug reports."*
- *"Plan next week's build-in-public posts for this repo."*

## 3. Install the Claude Skills

The `skills/` folder has 5 [Agent Skills](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview):

| Skill | Use it for |
|---|---|
| `x-thread-writer` | Blog post, README or notes → a tight thread |
| `x-release-announcer` | Changelog → a benefit-focused release post |
| `x-reply-assistant` | Triage mentions, draft replies for approval |
| `x-content-calendar` | Plan and schedule a week of posts |
| `x-analytics-review` | What worked, plus 3 actions for next week |

- **Claude Code:** copy the folders into `~/.claude/skills/` (or `.claude/skills/` in a project).
- **Claude apps:** zip a skill folder and upload it under Settings → Capabilities → Skills.

The skills work without the MCP server too. They output paste-ready text instead of posting.

## 4. Auto-announce releases (GitHub Action)

Add your four X keys as repository secrets (`X_API_KEY`, `X_API_SECRET`, `X_ACCESS_TOKEN`, `X_ACCESS_SECRET`), then create `.github/workflows/announce.yml`:

```yaml
name: Announce release on X
on:
  release:
    types: [published]

jobs:
  announce:
    if: ${{ !github.event.release.prerelease }}
    runs-on: ubuntu-latest
    steps:
      - uses: karthikrshet/x-agent-kit@v1
        with:
          mode: release
          # optional: "{repo} {name} {tag} {url} {highlights}"
          template: "🚀 {name} {tag} is out!\n\n{highlights}\n\n{url}"
          x-api-key: ${{ secrets.X_API_KEY }}
          x-api-secret: ${{ secrets.X_API_SECRET }}
          x-access-token: ${{ secrets.X_ACCESS_TOKEN }}
          x-access-secret: ${{ secrets.X_ACCESS_SECRET }}
```

The action pulls bullet points from your release notes, strips the `by @user in #123` noise, and drops highlights until the post fits.

Other modes: `mode: post` with `text:` (post anything from a workflow), and `mode: queue` (see below). Set `dry-run: "true"` to preview in the logs.

## 5. Schedule posts from git

Create `x-queue.yaml` at your repo root:

```yaml
posts:
  - id: launch
    at: 2026-12-01T09:30:00+05:30
    text: "Shipping v1.0 today 🚀 https://github.com/you/project"
  - id: deep-dive
    at: 2026-12-03T19:00:00+05:30
    thread: true
    text: |
      Long text that becomes a thread...
      ---
      Second post...
```

Copy [`.github/workflows/scheduled-posts.yml`](.github/workflows/scheduled-posts.yml) into your repo, swapping `uses: ./` for `uses: karthikrshet/x-agent-kit@v1`. Every 30 minutes it posts due items and commits `status: posted` with the URLs back to the file. Your content calendar becomes reviewable in PRs.

## 6. CLI

```bash
npx tsx src/cli.ts --help        # or: node dist/cli.js --help

x-agent-kit count "Will this fit?"
x-agent-kit preview examples/launch-thread.md
x-agent-kit thread examples/launch-thread.md --dry-run
x-agent-kit post "Hello from the terminal"
x-agent-kit queue add "Monday post" --at 2026-12-01T09:30:00+05:30
x-agent-kit queue run
x-agent-kit release --repo you/proj --tag v1.0.0 --url https://... --notes-file CHANGELOG.md --post
```

## Responsible automation

This kit is for **your own posts**: announcements, scheduled content, and replies you've approved. X's [automation rules](https://help.x.com/en/rules-and-policies/x-automation) prohibit bulk or duplicate posting, automated replies to people who didn't engage with you, and automated follows or likes. The kit deliberately has no follow, like or mass-DM features, and the reply skill never sends without approval.

## Development

```bash
npm install
npm test          # vitest
npm run typecheck
X_DRY_RUN=true npm run dev:cli -- preview examples/launch-thread.md
```

```
src/
  text.ts      weighted counting + thread splitter
  client.ts    X API v2 wrapper (dry-run, threads, search, metrics)
  queue.ts     YAML post queue
  release.ts   release notes → post
  mcp.ts       MCP server (stdio)
  cli.ts       CLI + GitHub Action entrypoint
skills/        Claude Agent Skills
action.yml     composite GitHub Action
```

Contributions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md). Ideas: media uploads, Bluesky/LinkedIn adapters, a best-time-to-post analyzer, polls.

## License

MIT © [Karthik Rajesh Shet](https://github.com/karthikrshet)
