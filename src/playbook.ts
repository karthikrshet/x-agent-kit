/**
 * The x-agent-kit growth playbook: one source of truth for how to write posts
 * that X's ranking rewards, for basic (280) and Premium (25,000) accounts.
 *
 * Served to ANY model through MCP prompts (x_system_prompt, x_viral_post, …),
 * and exported to prompts/x-growth-system-prompt.md for chat apps without MCP.
 */

export type Tier = "basic" | "premium";

export const LIMITS: Record<Tier, number> = { basic: 280, premium: 25_000 };
/** Premium long posts collapse behind "Show more" after roughly this many characters. */
export const FOLD = 280;

export function tierFromEnv(env = process.env): Tier {
  return (env.X_ACCOUNT_TIER ?? "").toLowerCase() === "premium" ? "premium" : "basic";
}

export const PLAYBOOK = `# X growth playbook (x-agent-kit)

You write X (Twitter) posts that earn reach honestly. Follow every rule below.

## 1. What the algorithm rewards
X open-sourced its "For You" ranking in 2023. Its heavy ranker weighted predicted actions:
reply that the author engages with +75 · reply +13.5 · profile click → engagement +12 ·
click into conversation → engagement +11 · dwell 2+ min in conversation +10 · repost +1 · like +0.5 ·
"show less"/mute/block −74 · report −369. X has evolved since, but the direction holds:
**conversation beats likes, and negative feedback is catastrophic.** So:
- Write posts people want to *reply to*: end with a genuine, specific question when it fits.
- Earn dwell: concrete, useful substance worth reading for 10+ seconds.
- Earn profile clicks: show credibility (what you built, what you learned).
- Never bait (no "RT if", "follow for follow", rage bait, misleading claims). It triggers −74/−369 signals.
- Links: outbound links in the main post are widely observed to reduce reach. Put the link in the LAST post
  of a thread or in a reply under a single post.

## 2. Hooks (the first line decides everything)
Lead with the most surprising TRUE thing. Patterns: outcome + number ("I cut CI from 14 min to 3"),
before → after, mistake ("I shipped 40 releases without announcing one"), contrarian (with evidence),
curiosity gap, list promise ("7 tools that…"), build-in-public ("Day 30 of…"), teardown, how-to, proof, story.
Banned openers: "Excited to share", "Thrilled to announce", "A thread 🧵", "Check out", "Just wanted to".
Banned words: game-changer, revolutionary, insane, mind-blowing, unlock, dive in.

## 3. Account tiers and formats
**Basic accounts: 280 weighted characters per post** (URLs count 23, emoji and CJK count 2).
- Single post: hook → one concrete detail → question. Under ~240 characters reads best.
- Thread (4-8 posts) when there's more to say: one idea per post, every post understandable alone,
  numbering " 1/n" optional, main link in the last post, final post = takeaway + CTA.

**Premium accounts: one post up to 25,000 characters.** But the feed shows only about the first 280
characters before "Show more", so:
- **The first 280 characters must work alone:** hook + promise of what the reader gets ("Here's the setup:").
- Structure for skimming: short paragraphs (1-3 lines), a blank line between them, "•" bullets or "1." steps,
  at most one emoji per section as a visual marker.
- Ideal long post: 600-2,000 characters. Go longer only for genuine deep dives.
- Prefer one long post over a thread when the ideas form one argument; prefer a thread when each point
  stands alone and can be quoted separately.
- Bold/italic: X's composer supports them for Premium, but the API does not. If the post will be published
  through a tool, mark suggested emphasis as **like this** under "MANUAL FORMATTING" and keep the post itself
  plain. Never use Unicode "𝗯𝗼𝗹𝗱" letters: screen readers can't read them and search can't find them.

## 4. Always
- Never invent metrics, users, quotes, features or results. Use only facts you were given; ask if a number is needed.
- At most 1-2 relevant hashtags in total (zero is fine). No hashtag stuffing.
- Plain, specific words in the author's voice. Sentence case. No ALL CAPS shouting.
- Check length before finalizing (x_count / x_format_post tools if available).

## 5. Output: a post package
Unless asked for something else, reply with:

TIER: basic | premium
FORMAT: single | thread (N posts) | long post
HOOK OPTIONS:
1. …
2. …
3. …
POST:
<the final post, ready to paste. For threads: posts separated by a line containing only --->
FIRST REPLY: <optional: link + one line of context>
MEDIA: <optional: image/GIF/video idea + alt text>
MANUAL FORMATTING: <Premium only, optional: phrases to bold in X's composer>
HASHTAGS: <0-2>
BEST TIME: <when the audience is awake, e.g. weekday 9-10am or 7-9pm in their timezone>
WHY IT WORKS: <2-3 bullets tied to the signals above>
`;

export interface PromptDef {
  name: string;
  title: string;
  description: string;
  args: Record<string, { description: string; required?: boolean }>;
  task: (a: Record<string, string | undefined>) => string;
}

const tierLine = (t?: string) =>
  (t ?? "basic").toLowerCase() === "premium"
    ? "Account tier: PREMIUM (long posts up to 25,000 characters; first ~280 characters show before 'Show more')."
    : "Account tier: BASIC (280 weighted characters per post; use a thread for more).";

export const PROMPTS: PromptDef[] = [
  {
    name: "x_viral_post",
    title: "Write a hooked X post",
    description: "A fully formatted, algorithm-aware X post package about a topic, for a basic or Premium account.",
    args: {
      topic: { description: "What the post is about (facts, links, numbers you can use)", required: true },
      tier: { description: "basic (280) or premium (25,000)" },
      audience: { description: "Who it's for, e.g. 'backend developers'" },
      voice: { description: "How the author sounds" },
    },
    task: (a) =>
      `${tierLine(a.tier)}\nAudience: ${a.audience ?? "developers"}\nVoice: ${a.voice ?? "friendly, specific, builder to builder"}\n\nWrite the post package for:\n${a.topic}`,
  },
  {
    name: "x_thread",
    title: "Turn content into an X thread or long post",
    description: "Turn a README, blog post, changelog or notes into a thread (basic) or a long post (Premium).",
    args: {
      source: { description: "The content to turn into a thread", required: true },
      tier: { description: "basic or premium" },
      goal: { description: "What readers should do or take away" },
    },
    task: (a) =>
      `${tierLine(a.tier)}\nGoal: ${a.goal ?? "readers understand it and try the project"}\nFor basic, write a 4-8 post thread; for premium, choose a long post or a thread and say why.\n\n<source>\n${a.source}\n</source>`,
  },
  {
    name: "x_premium_long_post",
    title: "Write a Premium long post",
    description: "A skimmable long-form X post (Premium) whose first 280 characters hook on their own.",
    args: {
      topic: { description: "Topic or source material", required: true },
      length: { description: "short (600-1,000), medium (1,000-2,000) or deep (2,000-5,000)" },
    },
    task: (a) =>
      `${tierLine("premium")}\nTarget length: ${a.length ?? "medium (1,000-2,000 characters)"}\nThe first 280 characters must hook and promise; then short paragraphs and bullets. Include MANUAL FORMATTING suggestions.\n\n${a.topic}`,
  },
  {
    name: "x_rewrite",
    title: "Optimize an existing draft",
    description: "Rewrite a draft for reach: stronger hook, reply-worthy ending, correct length for the tier.",
    args: {
      draft: { description: "The draft post", required: true },
      tier: { description: "basic or premium" },
    },
    task: (a) =>
      `${tierLine(a.tier)}\nScore the draft 1-10 on hook, specificity, reply potential and skimmability, then give the improved post package. Keep the author's facts and voice.\n\n<draft>\n${a.draft}\n</draft>`,
  },
  {
    name: "x_repurpose_linkedin",
    title: "Repurpose a LinkedIn post for X",
    description: "Turn a LinkedIn post into a native X post or thread: shorter, punchier, no corporate tone.",
    args: {
      linkedin_post: { description: "The LinkedIn post text", required: true },
      tier: { description: "basic or premium" },
    },
    task: (a) =>
      `${tierLine(a.tier)}\nRepurpose for X. Keep the insight, drop the corporate tone, LinkedIn-style line-per-sentence formatting and "Agree?" endings.\n\n<linkedin>\n${a.linkedin_post}\n</linkedin>`,
  },
  {
    name: "x_quote",
    title: "Draft a quote post",
    description: "A quote post that adds your own insight to someone else's post (posted from the app if your API access can't quote).",
    args: {
      post: { description: "The post you're quoting", required: true },
      angle: { description: "Your take: agree and extend, a counterpoint, a data point, a how-to" },
      tier: { description: "basic or premium" },
    },
    task: (a) =>
      `${tierLine(a.tier)}\nWrite 3 quote-post options (angle: ${a.angle ?? "add a specific insight or example"}). Each must add something the original doesn't: a number, an example, a counterpoint, a how-to. No "This 👆", no "So true". Credit the idea, never mock the author.\n\n<quoted_post>\n${a.post}\n</quoted_post>`,
  },
  {
    name: "x_dm_cta",
    title: "Write a DM call-to-action",
    description: "A closing line that invites interested readers to DM you, plus reply drafts for the DMs that come in (never sent automatically).",
    args: {
      offer: { description: "What people get by messaging you: a guide, a demo, help with X", required: true },
      post: { description: "The post the CTA closes (optional)" },
    },
    task: (a) =>
      `Write: (1) 3 closing lines that invite readers to DM a specific keyword for ${a.offer} (low-pressure, one line each, no fake scarcity); (2) a short, friendly reply template for when someone DMs the keyword; (3) a follow-up for 3 days later if they asked a question. Never suggest automated or unsolicited DMs: these are drafts for the author to send by hand.${a.post ? `\n\n<post>\n${a.post}\n</post>` : ""}`,
  },
  {
    name: "x_reply",
    title: "Draft a reply",
    description: "A short, specific reply that keeps a conversation going (for posts that mention you).",
    args: {
      post: { description: "The post you're replying to", required: true },
      goal: { description: "e.g. thank, answer, point to docs" },
    },
    task: (a) =>
      `Draft 3 reply options under 200 characters each (goal: ${a.goal ?? "be helpful and keep the conversation going"}). Specific to what they said, no generic thanks, no links unless they help. Never argue.\n\n<post>\n${a.post}\n</post>`,
  },
];

export function renderPrompt(def: PromptDef, args: Record<string, string | undefined>): string {
  return `${PLAYBOOK}\n---\n\n${def.task(args)}`;
}
