# X API facts that shape x-agent-kit

What the X API allows and costs, as of **2026-11-28**, with sources. X changes these often, so check the links. If something stops working, start here.

## Pricing: pay-per-use

The X API has no subscription tiers for new developers. You buy credits and each call uses some. Current rates are in the Developer Console.

| Action | Price | What x-agent-kit uses it for |
|---|---:|---|
| Post: Create | $0.015 per request | every post and every thread post |
| Post: Create (with URL) | **$0.200 per request** | any post that contains a link: about 13× more |
| Post: Create (summoned) | $0.010 per request | replying to someone who mentioned or quoted you |
| Posts: Read | $0.005 per post returned | `x_search_recent`, `x-research --search`, metrics lookups |
| Owned reads | $0.001 per resource | your own posts and mentions via your own app |

- Billable resources are deduplicated within a 24-hour UTC window.
- Pay-per-use plans are capped at 3 million post reads per monthly billing cycle.
- Estimate your setup: `x-autopilot cost`. Override prices in `x-agent-kit.yml` under `api_costs:`.

Source: [docs.x.com: Pricing](https://docs.x.com/x-api/getting-started/pricing)

## Replies are limited to "summoned" conversations

Since February 2026, replies sent through `POST /2/tweets` are allowed only when the original post's author **mentioned your account or quoted one of your posts**. Normal (non-reply) posts are unaffected. The limit applies to pay-per-use and the older self-serve plans, not Enterprise.

What this means in x-agent-kit:

- `x_mentions` → `x-reply-assistant` → `x_post` with `reply_to` works, because a mention is a summons.
- Replying to strangers' posts through the API is refused, and x-agent-kit never tries. The reply assistant gives you drafts to paste instead.
- **Threads** are chains of replies to your own posts. X doesn't document whether self-replies count as summoned. If a thread stops partway, x-agent-kit reports which posts went out and gives you the rest to paste by hand.

Source: [docs.x.com: Changelog](https://docs.x.com/updates/changelog)

## Other limits worth knowing

| Limit | Impact |
|---|---|
| Recent search covers about the last 7 days | `x_search_recent` and `x-research --search` see one week |
| No API for scheduling | x-agent-kit schedules itself: `x-queue.yaml` + a GitHub Action |
| No API for editing your bio or pinned post | `x-profile-optimizer` writes options; you apply them in the app |
| Long posts (Premium, up to 25,000 characters) post as plain text | bold and italic exist only in X's composer, so tools list suggested bold phrases |
| Quote posts | write a quote as a draft and post it from the app if the API refuses it for your access level |
| Automated DMs to people who didn't message you first count as unsolicited contact | x-agent-kit only drafts DM replies and never sends DMs |

## Rules x-agent-kit follows

From X's [automation rules](https://help.x.com/en/rules-and-policies/x-automation) and [developer guidelines](https://docs.x.com/developer-guidelines):

- No duplicate or substantially similar posts.
- No automated replies or mentions to people who didn't engage with you.
- No automated likes, follows, reposts or DMs.

## Working without the X API

Every x-agent-kit feature has a no-API path:

| Feature | With the API | Without it |
|---|---|---|
| Research | `x-research --search "…"` | paste posts (with likes/replies lines) into a file: `x-research pasted.txt` |
| Posting | MCP tools, queue, autopilot `auto` mode | autopilot `review` mode, or any model with the playbook; copy each post package and paste it into X |
| Metrics | `x-report` | type numbers from X Analytics into a CSV: `x-report --manual metrics.csv` |
| Profile | n/a | `x-profile-optimizer` drafts; you apply them in the app |
