---
name: x-dm-funnel
description: Turn interested readers into conversations. Writes a low-pressure call-to-action that invites a DM, plus reply drafts for incoming DMs that the user sends by hand. Use when the user wants leads, beta testers, clients or community members from their X posts.
---

# X DM Funnel

Public posts earn attention. A single, clear invitation turns the interested few into a conversation. Everything here is a **draft the user sends by hand**: x-agent-kit never sends DMs.

## 1. The invitation (end of a post or thread)

Pick one offer that's genuinely useful (a setup guide, a demo, a code review, early access) and one keyword:

- "Want the full config? DM me 'CONFIG' and I'll send it over."
- "Building something similar? Send me 'MCP' and tell me what you're stuck on."
- "Opening 10 beta spots this week. DM 'BETA' if you want one." (only if true)

Rules: one line, one keyword, real value, no fake scarcity, no "link in bio" bait chains. The `x_dm_cta` MCP prompt writes three options.

## 2. Replies to incoming DMs (drafts)

- **First reply:** thank them by name, deliver what you promised right away, and ask one question about their situation.
- **If they answer:** help specifically. Mention your project only if it truly fits.
- **Follow-up (3 days later, once):** a short check-in with one useful extra. Never more than one follow-up.

## 3. Respect the rules

- X's automation rules treat automated DMs to people who didn't message you first as unsolicited contact. Only reply to people who DMed you.
- Don't ask for personal or private information in public posts.
- Track keywords in a simple list (date, keyword, outcome), not in automated systems that message people.
