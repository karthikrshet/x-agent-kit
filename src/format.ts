import { FOLD, LIMITS, type Tier } from "./playbook.js";
import { splitThread, weightedLength } from "./text.js";

export type Format = "auto" | "single" | "thread" | "long";

export interface FormatCheck {
  level: "error" | "warning" | "tip";
  message: string;
}

export interface FormattedPost {
  tier: Tier;
  limit: number;
  format: "single" | "thread" | "long";
  posts: { n: number; length: number; text: string }[];
  /** Premium long posts: what the feed shows before "Show more". */
  preview?: string;
  checks: FormatCheck[];
}

const URL_RE = /https?:\/\/\S+/;
const HASHTAG_RE = /(^|\s)#\w+/g;
const FAKE_BOLD_RE = /[\u{1D400}-\u{1D7FF}]/u;
const WEAK_OPENER_RE = /^(excited to|thrilled to|so,|just wanted to|check out|a thread|🧵)/i;
const BAIT_RE = /(follow for follow|f4f|like for like|rt (if|to win)|retweet (if|to win))/i;
const QUESTION_RE = /\?\s*$|\b(what do you think|which one|how do you|what's your|tell me)\b/i;

/** Brand-safety words from X_BANNED_WORDS (comma-separated). */
export function bannedFromEnv(env = process.env): string[] {
  return (env.X_BANNED_WORDS ?? "").split(",").map((w) => w.trim()).filter(Boolean);
}

/** Clean up whitespace without touching the author's words. */
export function tidy(text: string): string {
  return text
    .replace(/\r\n/g, "\n")
    .replace(/[ \t]+$/gm, "")
    .replace(/\n{3,}/g, "\n\n")
    .trim();
}

/**
 * Shape text into a post for the account tier:
 * - basic: one post if it fits in 280, else a thread
 * - premium: one long post (up to 25,000), unless a thread is asked for
 * and report anything the ranking punishes.
 */
export function formatPost(input: string, tier: Tier = "basic", format: Format = "auto", banned: string[] = bannedFromEnv()): FormattedPost {
  const text = tidy(input);
  const limit = LIMITS[tier];
  const checks: FormatCheck[] = [];
  const explicitThread = /\n\s*---\s*\n/.test(text);

  let shape: FormattedPost["format"];
  if (format === "thread" || (format === "auto" && explicitThread)) shape = "thread";
  else if (format === "long" || (format === "auto" && tier === "premium" && weightedLength(text) > LIMITS.basic)) shape = "long";
  else if (format === "single") shape = "single";
  else shape = weightedLength(text) <= LIMITS.basic ? "single" : "thread";

  if (shape === "long" && tier !== "premium") {
    checks.push({ level: "error", message: "Long posts need X Premium. Use a thread, or set tier to premium." });
    shape = "thread";
  }

  const parts = shape === "thread" ? splitThread(text, { maxLength: LIMITS.basic }) : [text];
  const posts = parts.map((t, i) => ({ n: i + 1, length: weightedLength(t), text: t }));
  const first = posts[0]?.text ?? "";
  const all = posts.map((p) => p.text).join("\n");

  for (const p of posts) {
    const max = shape === "long" ? limit : LIMITS.basic;
    if (p.length > max) checks.push({ level: "error", message: `Post ${p.n} is ${p.length}/${max} characters.` });
  }
  if (!text) checks.push({ level: "error", message: "The post is empty." });

  // Hook
  const firstLine = first.split("\n")[0];
  if (WEAK_OPENER_RE.test(firstLine)) checks.push({ level: "warning", message: "Weak opener: lead with the outcome or the most surprising true fact." });
  if (!/\d/.test(firstLine) && !/(→|->|\bvs\b|\binstead of\b|\bwithout\b|\?)/i.test(firstLine))
    checks.push({ level: "tip", message: "Hooks with a concrete number, contrast or question tend to stop the scroll." });

  // Conversation
  const last = posts[posts.length - 1]?.text ?? "";
  if (!QUESTION_RE.test(last)) checks.push({ level: "tip", message: "End with a genuine question: replies are weighted far above likes." });

  // Links
  if (shape === "thread" && posts.length > 1 && URL_RE.test(first))
    checks.push({ level: "warning", message: "Link in the first post: move it to the last post." });
  if (shape !== "thread" && URL_RE.test(text))
    checks.push({ level: "tip", message: "Outbound links tend to reduce reach: consider putting the link in a first reply." });
  if (URL_RE.test(all))
    checks.push({ level: "tip", message: "Via the X API, a post with a link costs $0.20 instead of $0.015 (pay-per-use pricing, Nov 2026)." });
  for (const w of banned) {
    if (w && new RegExp(`(?<![\\p{L}\\p{N}])${w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}(?![\\p{L}\\p{N}])`, "iu").test(all))
      checks.push({ level: "error", message: `Contains "${w}" from your banned words list.` });
  }

  // Hygiene
  const tags = all.match(HASHTAG_RE)?.length ?? 0;
  if (tags > 2) checks.push({ level: "warning", message: `${tags} hashtags: use at most 1-2.` });
  if (BAIT_RE.test(all)) checks.push({ level: "error", message: "Engagement bait ('RT if', 'follow for follow') gets posts down-ranked or reported." });
  if (FAKE_BOLD_RE.test(all))
    checks.push({ level: "warning", message: "Unicode 'bold' letters can't be read by screen readers or found by search. Use plain text, and bold in X's composer if needed." });

  // Premium long-post structure
  let preview: string | undefined;
  if (shape === "long") {
    preview = cutAtFold(text);
    if (!/[:.!?]\s*$/.test(preview.trim()) && weightedLength(text) > FOLD)
      checks.push({ level: "tip", message: "The feed cuts the post at about 280 characters: end that part on a complete hook + promise." });
    const paras = text.split(/\n\s*\n/);
    if (paras.some((p) => p.length > 420)) checks.push({ level: "warning", message: "Break paragraphs over ~3 lines: long posts are skimmed." });
    if (weightedLength(text) > 600 && paras.length < 3) checks.push({ level: "warning", message: "Add blank lines between ideas so the post is skimmable." });
    if (weightedLength(text) > 5000) checks.push({ level: "tip", message: "Over 5,000 characters: most readers stop earlier; consider an X Article or a thread." });
  }

  return { tier, limit, format: shape, posts, preview, checks };
}

/** Roughly what the feed shows before "Show more": up to 280 characters, cut at a word. */
export function cutAtFold(text: string): string {
  if (weightedLength(text) <= FOLD) return text;
  let out = "";
  for (const word of text.split(/(\s+)/)) {
    if (weightedLength(out + word) > FOLD) break;
    out += word;
  }
  return out.trimEnd() + "…";
}
