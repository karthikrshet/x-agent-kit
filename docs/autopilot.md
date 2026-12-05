# Daily autopilot

The autopilot keeps your project visible on X **every day**, from real work you already did. No blank page, and no invented claims.

```mermaid
flowchart LR
    S[📦 Sources<br/>commits · releases · PRs<br/>inbox notes · LinkedIn export<br/>blog feeds · evergreen tips] --> P[🧭 Pick<br/>priority × learned weight]
    P --> W[✍️ Write<br/>LLM or templates]
    W --> V{✅ Validate + score}
    V -- errors / low score --> W
    V -- ok --> Q[🗓️ x-queue.yaml<br/>today's free slots]
    Q -- auto mode --> X[🐦 X · Bluesky · LinkedIn]
    Q -- review mode --> PR[👀 Pull request<br/>merge = approve] --> X
    X --> R[📊 Weekly report<br/>engagement by kind] --> P
```

## How a day works

1. **07:00 (your cron):** the `X autopilot` workflow runs `x-autopilot run`.
2. **Gather:** it collects material from the last 7 days that hasn't been used yet:

   | Source | What it finds | Config |
   |---|---|---|
   | Commits | `feat:`, `fix:`, `perf:` commits (add `[no-x]` to skip one) | `sources.git` |
   | GitHub | published releases, merged PRs from people, new good first issues | `sources.github` |
   | Other repos | the same, plus `feat:`/`fix:`/`perf:` commits, from more repos: `owner/name`, or `owner/*` for all your public repos pushed this week | `sources.repos` |
   | Inbox | `.md` / `.txt` notes you drop in a folder: wins, lessons, talk notes, drafts | `sources.inbox` |
   | LinkedIn | your posts from LinkedIn's data export (`Shares.csv`), repurposed for X | `sources.linkedin_export` |
   | Feeds | new articles from RSS/Atom feeds (dev.to, Hashnode, Medium, your blog) | `sources.feeds` |
   | Evergreen | tips/FAQs you list, rotated when nothing else is new | `sources.evergreen` |

3. **Pick:** releases beat PRs, which beat commits and notes. Each kind's priority is multiplied by a weight the weekly report learns from your own results.
4. **Write:** with an LLM key, any provider (Claude, OpenAI, Kimi, DeepSeek, Gemini, Groq, Mistral, OpenRouter, Ollama), using the hook and algorithm rules from the skills. Without a key, built-in templates.
5. **Check:** each draft runs through `x-validate` and the reach scorer. Errors and low scores go back to the model to fix (up to 3 tries). If it still fails, the template is used, and if that fails too, the item is skipped.
6. **Schedule:** posts go into today's free `post_times` in your timezone, never within 30 minutes of another post, never over `posts_per_day`.
7. **Publish:**
   - `mode: auto`: the queue is committed and `scheduled-posts.yml` (every 15 minutes) posts each item at its time, then cross-posts to Bluesky/LinkedIn if `also` is set.
   - `mode: review`: the autopilot opens a pull request with the drafts. Edit the text if you like and merge to schedule them, or close it to skip.
   - `mode: manual` (free, no X API): the autopilot opens an issue with the day's posts and their suggested times. You copy each one into X yourself. Nothing is queued, and no X secrets are needed.
8. **Remember:** `.x-agent-kit/state.json` records what was used and posted, so nothing is posted twice.

**Mondays:** `x-report` reads last week's posted items, fetches their metrics, scores them (replies and quotes ×3, reposts and bookmarks ×2, likes ×1), writes a report (in the run summary and, optionally, an issue), and shifts weights toward the content kinds that performed best.

## Set up in 5 minutes

```bash
pip install git+https://github.com/karthikrshet/x-agent-kit
x-autopilot init        # creates x-agent-kit.yml and content/inbox/
x-autopilot plan        # preview today's posts; writes nothing
```

Copy [`examples/workflows/autopilot.yml`](../examples/workflows/autopilot.yml) and [`examples/workflows/scheduled-posts.yml`](../examples/workflows/scheduled-posts.yml) to `.github/workflows/`, then add repository secrets:

| Secret | Needed for |
|---|---|
| `X_API_KEY`, `X_API_SECRET`, `X_ACCESS_TOKEN`, `X_ACCESS_SECRET` | posting (required) |
| `LLM_API_KEY` | AI-written posts (optional; templates otherwise) |
| `X_BEARER_TOKEN` | the weekly report's metrics |
| `BLUESKY_HANDLE`, `BLUESKY_APP_PASSWORD` | `also: [bluesky]` |
| `LINKEDIN_ACCESS_TOKEN`, `LINKEDIN_AUTHOR_URN` | `also: [linkedin]` (token with `w_member_social`) |

In Claude Code, `/x-agent-kit:autopilot` does this setup for you.

## Configuration

```yaml
autopilot:
  enabled: true
  mode: review            # review | auto | manual
  timezone: Asia/Kolkata
  posts_per_day: 2        # 1-8
  post_times: ["09:30", "19:00"]
  min_score: 55           # reach score a draft must reach
  voice: "friendly, specific, developer to developer"
  project: my-lib         # default: repo name
  link: https://github.com/me/my-lib
  also: [bluesky, linkedin]
  sources:
    git: true
    github: true
    repos: ["me/*"]       # or ["me/other-lib", "me/cli"]
    inbox: content/inbox
    linkedin_export: content/linkedin/Shares.csv
    feeds: ["https://dev.to/feed/me"]
    evergreen: ["A real tip about my-lib", "An FAQ answer"]
  llm:
    provider: kimi        # anthropic (default), openai, kimi, deepseek, gemini, groq, mistral, openrouter, together, ollama, lmstudio
    model: <model-id>     # required for non-Anthropic providers
    # base_url: https://…  # any other OpenAI-compatible API
```

## LinkedIn → X

LinkedIn's API doesn't let apps read your posts, so the autopilot uses your own data export: LinkedIn → **Settings → Data privacy → Get a copy of your data → Posts**. Put `Shares.csv` at `content/linkedin/Shares.csv`. Each post with substance is rewritten for X once: shorter, a sharper hook, no corporate tone. Or paste any post into `content/inbox/`.

Going the other way (X → LinkedIn), set `also: [linkedin]`. Threads are joined into one LinkedIn post.

## Safety rails

- **Real material only:** with nothing new, it posts an evergreen tip or nothing.
- **No duplicates:** text hashes are remembered, and X rejects duplicate posts anyway.
- **Steady volume:** at most `posts_per_day` (max 8), at least 30 minutes apart, never in a burst.
- **Validator gate:** nothing over the limit, no link-first threads, no engagement-bait phrases.
- **Review mode** for a human check, **dry run** (`X_DRY_RUN=true`) for testing, and `enabled: false` as an off switch.
- **One network failing** (e.g. LinkedIn) never blocks the X post. Results are recorded per network in the queue.
