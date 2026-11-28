import twitterText from "twitter-text";

/** X's weighted length (URLs = 23, emoji/CJK = 2, etc.). */
export function weightedLength(text: string): number {
  return twitterText.parseTweet(text).weightedLength;
}

export function isValidPost(text: string, maxLength = 280): boolean {
  const len = weightedLength(text);
  return text.trim().length > 0 && len <= maxLength;
}

export interface SplitOptions {
  /** Max weighted length per post (280 for standard accounts). */
  maxLength?: number;
  /** Append " 1/n" counters to each post. */
  numbering?: boolean;
}

/**
 * Split long text into a thread. Respects explicit breaks ("\n---\n"),
 * then paragraphs, then sentences, then words. Never cuts URLs.
 */
export function splitThread(input: string, opts: SplitOptions = {}): string[] {
  const maxLength = opts.maxLength ?? 280;
  const numbering = opts.numbering ?? true;
  // Reserve room for " 99/99" when numbering.
  const budget = numbering ? maxLength - 6 : maxLength;

  const explicit = input
    .split(/\n\s*---\s*\n/)
    .map((s) => s.trim())
    .filter(Boolean);

  const chunks: string[] = [];
  for (const block of explicit) {
    if (weightedLength(block) <= budget) {
      chunks.push(block);
      continue;
    }
    chunks.push(...packUnits(block, budget));
  }

  if (!numbering || chunks.length <= 1) return chunks;
  const n = chunks.length;
  return chunks.map((c, i) => `${c} ${i + 1}/${n}`);
}

function packUnits(block: string, budget: number): string[] {
  const paragraphs = block.split(/\n{2,}/).map((p) => p.trim()).filter(Boolean);
  const units: string[] = [];
  for (const p of paragraphs) {
    if (weightedLength(p) <= budget) {
      units.push(p);
      continue;
    }
    // Split only where punctuation is followed by whitespace, so URLs/domains stay intact.
    const sentences = p.split(/(?<=[.!?]["')\]]*)\s+/);
    for (const s of sentences.map((x) => x.trim()).filter(Boolean)) {
      if (weightedLength(s) <= budget) units.push(s);
      else units.push(...splitWords(s, budget));
    }
  }

  const out: string[] = [];
  let current = "";
  for (const u of units) {
    const candidate = current ? `${current}\n\n${u}` : u;
    // Join sentences from the same paragraph with a space for readability.
    const spaced = current ? `${current} ${u}` : u;
    const joined = weightedLength(spaced) <= budget ? spaced : candidate;
    if (weightedLength(joined) <= budget) {
      current = joined;
    } else {
      if (current) out.push(current);
      current = u;
    }
  }
  if (current) out.push(current);
  return out;
}

function splitWords(sentence: string, budget: number): string[] {
  const words = sentence.split(/\s+/);
  const out: string[] = [];
  let current = "";
  for (const w of words) {
    const candidate = current ? `${current} ${w}` : w;
    if (weightedLength(candidate) <= budget) current = candidate;
    else {
      if (current) out.push(current);
      current = w;
    }
  }
  if (current) out.push(current);
  return out;
}
