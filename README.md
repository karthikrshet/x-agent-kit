<div align="center">

<img src="assets/banner.png" alt="x-agent-kit: your AI growth team for X, built for open source" width="100%"/>

# x-agent-kit

Draft, validate, schedule and announce on X from **Claude, Cursor, Copilot, Codex, Gemini, Kimi** or **any LLM**.<br/>
Every post is previewed and approved by you. MIT licensed.

[![CI](https://github.com/karthikrshet/x-agent-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/karthikrshet/x-agent-kit/actions/workflows/ci.yml)
[![CodeQL](https://github.com/karthikrshet/x-agent-kit/actions/workflows/codeql.yml/badge.svg)](https://github.com/karthikrshet/x-agent-kit/actions/workflows/codeql.yml)
![License: MIT](https://img.shields.io/badge/license-MIT-black)
![MCP](https://img.shields.io/badge/MCP-12%20tools-6f42c1)
![Skills](https://img.shields.io/badge/skills-9-0a7cff)
![Agents](https://img.shields.io/badge/agents-5-ff6b00)
![Node](https://img.shields.io/badge/node-%E2%89%A518-339933)
![Python](https://img.shields.io/badge/python-%E2%89%A53.10-3776ab)

[See it in action](#-see-it-in-action) · [Autopilot](#-daily-autopilot) · [Quick start](#-quick-start) · [How it works](#-how-it-works-the-agentic-workflow) · [Features](#-whats-inside) · [Integrations](#-works-with-every-ai-tool) · [Algorithm](#-built-on-xs-published-ranking-signals) · [Contributing](#-contributing)

</div>

---

## Why x-agent-kit?

You ship great code. Then nobody hears about it, because posting consistently on X is a second job.

| Without x-agent-kit | With x-agent-kit |
|---|---|
| Copy-paste release notes into X (or forget) | Every GitHub release is announced automatically |
| Stare at a blank box, post "Excited to share…" | Agents find angles in your commits and write hooks that stop the scroll |
| Guess what the algorithm wants | Drafts are scored against X's published ranking signals |
| Typos, 281-char fails, link-first threads | A validator catches errors before anything ships |
| Content calendar in your head | `x-queue.yaml` in git, reviewed in PRs, posted on schedule |
| Posting daily takes an hour a day | The **daily autopilot** writes and posts from your commits, releases, notes and LinkedIn |
| One network at a time | Each post can go to **X, Bluesky and LinkedIn** at once |
| Locked into one AI tool or SaaS | Works with 20+ AI tools and models, self-hosted, MIT |

**You stay in control:** dry-run by default, preview before every post, no auto-follows, likes, DMs or reply spam.

---

## 🎬 See it in action

<div align="center">

<img src="assets/demo.svg" alt="Animated demo: agents draft a post from your repo, the validator catches a mistake and fixes it, you approve, and posts land in the feed" width="100%"/>

*From terminal to timeline: agents draft from your repo → the validator fixes mistakes → you approve → it ships.*

▶️ **[Watch the full 30-second explainer with music (MP4)](docs/x-agent-kit-explainer.mp4)** · 🎙️ [Voiceover script](docs/video-script.md)

</div>

---

## 🤖 Daily autopilot

Turn it on once, and your project posts every day from real work:

```
07:00  gather   → new commits, releases, merged PRs, inbox notes, LinkedIn export, blog feeds
       write    → any LLM (or templates), with hook + algorithm rules
       check    → validator + reach score; rewrite or drop weak drafts
       schedule → today's slots in your timezone (e.g. 09:30 and 19:00)
09:30  post     → X (+ Bluesky, LinkedIn)
Mon    report   → engagement by content kind → the autopilot leans into what works
```

- **Two modes:** `auto` posts on its own; `review` opens a PR every morning, and merging it is your approval.
- **Never invents:** no new material means an evergreen tip or no post. Nothing is posted twice.
- **LinkedIn → X:** drop in your LinkedIn data export and each post is rewritten for X.
- **Free:** runs on GitHub Actions, with any model or none.

```bash
pip install git+https://github.com/karthikrshet/x-agent-kit
x-autopilot init   # creates x-agent-kit.yml + content/inbox/
x-autopilot plan   # preview today's posts
```

Full guide: **[docs/autopilot.md](docs/autopilot.md)** · Claude Code: `/x-agent-kit:autopilot`

---

## 🚀 Quick start

Pick your path. Each takes about 2 minutes.

### A. Claude Code: everything in one command

```
/plugin marketplace add karthikrshet/x-agent-kit
/plugin install x-agent-kit@x-agent-kit
```

You get 9 skills, 5 agents, 5 slash commands and the MCP server. Claude Code asks for your X keys and stores them in your keychain. Dry run is on by default. Then:

```
/x-agent-kit:thread README.md        # README → validated launch thread
/x-agent-kit:announce v1.2.0         # release notes → announcement
/x-agent-kit:plan-week               # a week of build-in-public posts, scheduled
/x-agent-kit:launch                  # X + HN + Reddit + LinkedIn launch plan
/x-agent-kit:autopilot               # set up daily auto-posting for this repo
```

### B. Any AI tool: MCP server (Cursor, VS Code, Codex, Gemini CLI, Windsurf, Claude Desktop…)

```bash
git clone https://github.com/karthikrshet/x-agent-kit
```

```json
{
  "mcpServers": {
    "x-agent-kit": {
      "command": "node",
      "args": ["/ABSOLUTE/PATH/x-agent-kit/server/x-agent-kit-mcp.mjs"],
      "env": { "X_API_KEY": "...", "X_API_SECRET": "...", "X_ACCESS_TOKEN": "...", "X_ACCESS_SECRET": "...", "X_DRY_RUN": "true" }
    }
  }
}
```

No `npm install`: the server is a single self-contained file. Per-tool guides: **[integrations/](integrations/)**.

### C. Any OpenAI-compatible model: Kimi, OpenAI, DeepSeek, Gemini, Ollama…

```bash
pip install openai mcp
export MOONSHOT_API_KEY=...   X_DRY_RUN=true
python integrations/llm_bridge.py --provider kimi --model <kimi-model-id> \
  "Read my README, write a 5-post launch thread and preview it"
```

### D. Zero AI: GitHub Action that announces your releases

```yaml
# .github/workflows/announce.yml
on: { release: { types: [published] } }
jobs:
  announce:
    runs-on: ubuntu-latest
    steps:
      - uses: karthikrshet/x-agent-kit@v1
        with:
          mode: release
          x-api-key: ${{ secrets.X_API_KEY }}
          x-api-secret: ${{ secrets.X_API_SECRET }}
          x-access-token: ${{ secrets.X_ACCESS_TOKEN }}
          x-access-secret: ${{ secrets.X_ACCESS_SECRET }}
```

Publishing a GitHub release produces a post like this on X:

```
🚀 my-lib v1.2.0 is out!

• Export to JSON with --json
• Fix crash on empty config
• Dark mode support

https://github.com/you/my-lib/releases/tag/v1.2.0
```

<details>
<summary><b>🔑 Getting X API keys (2 minutes)</b></summary>

1. Go to [developer.x.com](https://developer.x.com) and create a project and app.
2. **User authentication settings**: set permissions to **Read and write**.
3. **Keys and tokens**: copy the API Key and Secret, then generate the Access Token and Secret. Generate the token *after* switching to Read and write, or posting returns 403.
4. Put them in GitHub Secrets, your MCP config, or a local `.env` (see `.env.example`).

Posting needs an X developer account. Search, mentions and metrics depend on your API plan; check X's current pricing.
</details>

---

## 🧠 How it works: the agentic workflow

```mermaid
flowchart LR
    A[📦 Your repo<br/>README · commits · releases] --> B[🧭 Growth Strategist<br/>finds post angles]
    B --> C[✍️ Skills<br/>hooks · threads · algorithm]
    C --> D[✂️ Thread Editor<br/>tightens + scores]
    D --> E{✅ Validator<br/>length · dupes · spam}
    E -- errors --> C
    E -- clean --> F[👀 You preview<br/>& approve]
    F -- post now --> G[🐦 X]
    F -- schedule --> H[🗓️ x-queue.yaml<br/>PR + compliance review]
    H -- GitHub Action cron --> G
    G --> I[💬 Community Manager<br/>mentions → reply drafts]
    G --> J[📊 Analytics Review<br/>what worked → next week]
    J --> B
```

1. **Understand.** The growth strategist reads your repo and finds the stories in it (a perf win in a commit, a feature users asked for).
2. **Write.** Skills turn each angle into posts with proven hook patterns, shaped around the signals X's ranking rewards.
3. **Check.** The editor tightens and scores the draft. The validator blocks anything X would reject or flag, and the agent fixes it and retries.
4. **Approve.** You see the exact text. Nothing posts without your OK (or a reviewed PR to the queue).
5. **Ship.** Post now, or schedule in git, where a cron Action publishes on time and commits the result.
6. **Learn.** Reply drafts keep conversations going (the strongest ranking signal), and weekly analytics feed back into the plan.

---

## 📦 What's inside

### 🧩 9 Skills: the know-how

| Skill | What it does |
|---|---|
| `x-thread-writer` | README, blog or notes → tight 4-8 post thread |
| `x-viral-hooks` | 12 hook patterns for builders; 5 options, then the best honest one |
| `x-algorithm-optimizer` | Scores drafts against X's published ranking weights and rewrites them |
| `x-release-announcer` | Changelog → benefit-focused release post |
| `x-repurpose` | Commits, PRs, issues, blogs, talks → a batch of native posts |
| `x-content-calendar` | Plans and schedules a realistic week of posts |
| `x-reply-assistant` | Triages mentions and drafts replies for approval |
| `x-analytics-review` | What worked, what didn't, 3 actions for next week |
| `x-profile-optimizer` | Bio, pinned post and header that convert profile visits |

### 🤖 5 Agents: the team

| Agent | Role |
|---|---|
| `x-growth-strategist` | Mines your repo for 10+ post angles and builds a 2-week plan |
| `x-thread-editor` | Ruthless editor: hooks, specificity, validator, before/after score |
| `x-community-manager` | Mentions → triage → reply drafts → GitHub issues from repeated feedback |
| `x-launch-coordinator` | Readiness check, then X + Show HN + Reddit + LinkedIn + Product Hunt timeline |
| `x-compliance-reviewer` | Blocks duplicates, spam signals, rule violations and leaked secrets |

### 🛠️ 12 MCP tools: the hands

`x_preview_thread` · `x_count` · `x_post` · `x_post_thread` · `x_delete` · `x_queue_add` · `x_queue_list` · `x_release_post` · `x_search_recent` · `x_mentions` · `x_metrics` · `x_whoami`

### ✅ Python validator and reach scorer

```bash
pip install git+https://github.com/karthikrshet/x-agent-kit

x-validate queue x-queue.yaml             # lint scheduled posts
x-validate thread launch.thread.md        # lint a thread draft
x-validate score "Excited to share my project!!! #ai #ml #dev"
#  Reach score: 42/100 (grade D)
#  → Drop the weak opener and lead with the outcome.
#  → End with a genuine question to invite replies…
```

It catches: over-length posts (X's weighted counting: URLs = 23, emoji = 2), duplicate posts and IDs, missing timezones, posts scheduled too close together, link-first threads, hashtag stuffing, engagement bait, ALL CAPS and stale items. Output formats: text, `--format json`, or `--format github` (inline PR annotations).

Also available as a **pre-commit hook** and a **GitHub Action** (`mode: validate`):

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/karthikrshet/x-agent-kit
    rev: v1
    hooks:
      - id: x-queue-validate
```

### ✍️ `x-draft`: a drafting agent that fixes its own mistakes

```bash
pip install "x-agent-kit[agent] @ git+https://github.com/karthikrshet/x-agent-kit"
x-draft README.md --goal "launch thread" --out launch.thread.md                       # Claude
x-draft README.md --provider kimi --model <kimi-model-id>                             # Kimi
x-draft CHANGELOG.md --provider ollama --model <local-model>                          # fully local
```

It drafts, runs the validator, sends the errors back to the model, and repeats until the thread is clean.

### 🗓️ Git-based post queue

```yaml
# x-queue.yaml: your content calendar, reviewable like code
posts:
  - id: launch
    at: 2026-12-01T09:30:00+05:30
    text: "Shipping v1.0 today: …"
  - id: deep-dive
    at: 2026-12-03T19:00:00+05:30
    thread: true
    text: |
      First post…
      ---
      Second post…
```

The [scheduled workflow](examples/workflows/scheduled-posts.yml) posts due items every 30 minutes and commits `status: posted` with the live URLs back to the file.

### 🌐 Cross-posting to Bluesky and LinkedIn

Add `also: [bluesky, linkedin]` to a queue item (or to the autopilot config). After the X post succeeds, it goes to Bluesky (as a thread, with clickable links) and LinkedIn (a thread becomes one post). If one network fails, the others still post, and each result is recorded in the queue.

### 📊 Weekly report

`x-report` (or `mode: report` in the Action) fetches last week's metrics, ranks your posts, breaks results down by content kind, opens an optional GitHub issue, and updates the autopilot's weights so it picks more of what works.

### ⌨️ CLI

```bash
node server/x-agent-kit.mjs preview examples/launch-thread.md
node server/x-agent-kit.mjs thread  examples/launch-thread.md --dry-run
node server/x-agent-kit.mjs post "Hello from the terminal"
node server/x-agent-kit.mjs queue add "Monday post" --at 2026-12-01T09:30:00+05:30
node server/x-agent-kit.mjs release --repo you/proj --tag v1.0.0 --url https://… --notes-file CHANGELOG.md
```

---

## 🔌 Works with every AI tool

| | Tool / model | How |
|---|---|---|
| 🟠 | **Claude Code** | Plugin: skills, agents, commands, MCP |
| 🟠 | **Claude Desktop / claude.ai** | MCP + Skills upload |
| ⚫ | **Cursor**, **Windsurf**, **Cline / Roo**, **Zed**, **Continue**, **Goose** | MCP |
| 🔵 | **VS Code + GitHub Copilot** | MCP (agent mode) |
| 🟢 | **OpenAI Codex CLI**, **OpenAI API / Agents SDK** | MCP / bridge |
| 🔷 | **Gemini CLI / Gemini API** | MCP / bridge |
| 🌙 | **Kimi (Moonshot)** API & CLI | Bridge / MCP |
| 🐳 | **DeepSeek**, **Groq**, **Mistral**, **OpenRouter**, **Together** | Bridge |
| 🦙 | **Ollama**, **LM Studio** (local, private) | Bridge / MCP |
| 🦜 | **LangChain / LangGraph**, **LlamaIndex** | MCP adapters |

Three layers make it universal: the **MCP server** (the open standard), **function-calling schemas** plus a universal **bridge** for any tool-calling model, and **[AGENTS.md](AGENTS.md)**, which coding agents read automatically. Setup guides: **[integrations/](integrations/)**.

---

## 📈 Built on X's published ranking signals

In 2023 X open-sourced its "For You" ranking. Its heavy ranker weighted predicted actions like this:

| Action | Weight |
|---|---:|
| Reply that the author engages with | **+75** |
| Reply | +13.5 |
| Profile click → engagement | +12 |
| Click into conversation → engagement | +11 |
| Repost | +1 |
| Like | +0.5 |
| "Show less" / mute / block | **−74** |
| Report | **−369** |

**Conversation beats likes, and negative feedback is brutal.** That's why x-agent-kit writes hooks that earn replies, puts links in the last post, helps you reply to your replies, and blocks engagement bait. X's ranking has evolved since 2023, so the kit treats these as the clearest public guide, not a promise of virality. Details: [`skills/x-algorithm-optimizer`](skills/x-algorithm-optimizer/SKILL.md).

---

## 🛡️ Responsible by design

- **Human in the loop**: preview and approval before posting; the reply assistant never sends on its own
- **Dry-run by default** in the plugin, guides and examples
- **No growth hacks that get accounts banned**: no mass follow/like/DM, no auto-replies to strangers, no duplicate posts (all blocked by design and by the validator)
- **Secrets stay secret**: keychain (plugin), GitHub Secrets, env vars; the Action uses env vars to prevent shell injection
- **Hardened repo**: CodeQL, Dependabot, CI on Node 18/20/22 and Python 3.10-3.13, end-to-end MCP tests

Follow X's [automation rules](https://help.x.com/en/rules-and-policies/x-automation). This kit is for **your own** posts.

---

## 🗂️ Project structure

```
x-agent-kit/
├── .claude-plugin/        plugin.json + marketplace.json (Claude Code)
├── skills/                9 Agent Skills (SKILL.md)
├── agents/                5 subagents
├── commands/              5 slash commands
├── server/                bundled MCP server + CLI (zero install)
├── src/                   TypeScript source: X client, splitter, queue, MCP, CLI
├── python/x_agent_kit/    validator, reach scorer, x-draft agent, autopilot + report
├── integrations/          20+ tool guides, tool schemas, llm_bridge.py
├── examples/              drop-in workflows, queue, thread drafts
├── x-agent-kit.yml        autopilot config (this repo dogfoods it)
├── action.yml             GitHub Action (autopilot · queue · release · post · validate · report)
└── AGENTS.md              instructions for any AI coding agent
```

---

## 🗺️ Roadmap

- [ ] Image and video uploads in posts
- [ ] Polls
- [x] Daily autopilot with weekly learning
- [x] Bluesky and LinkedIn cross-posting
- [ ] Mastodon and Threads adapters
- [ ] Best-time-to-post analyzer from your own metrics
- [ ] Remote (HTTP) MCP server for ChatGPT connectors
- [ ] Publish to npm and PyPI

Want one of these? 👍 the issue or open a PR.

---

## 🤝 Contributing

PRs are welcome, from typo fixes to new skills, agents and integration guides. Start with **[CONTRIBUTING.md](CONTRIBUTING.md)** and the [`good first issue`](https://github.com/karthikrshet/x-agent-kit/labels/good%20first%20issue) label. Please follow the [Code of Conduct](CODE_OF_CONDUCT.md). Security issues: see [SECURITY.md](SECURITY.md).

If x-agent-kit helps you ship, **⭐ star the repo**. It helps other builders find it.

---

## 📄 License

[MIT](LICENSE) © 2026 [Karthik Rajesh Shet](https://github.com/karthikrshet). Free to use, modify and distribute, commercially or not. Just keep the copyright notice.

<div align="center">
<sub>Built with ❤️ in Bengaluru for builders everywhere · <a href="https://karthikrajeshshet.vercel.app">karthikrajeshshet.vercel.app</a></sub>
</div>
