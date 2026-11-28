import { readFileSync, writeFileSync, existsSync } from "node:fs";
import { randomUUID } from "node:crypto";
import YAML from "yaml";
import type { XClient, PostedTweet } from "./client.js";
import { splitThread } from "./text.js";
import { crossPost } from "./networks.js";

/**
 * A git-friendly post queue stored as YAML. Commit it to your repo and let
 * the scheduled GitHub Action publish whatever is due.
 *
 * posts:
 *   - id: launch
 *     at: 2026-12-01T09:30:00+05:30
 *     text: "Shipping v1.0 today 🚀"
 *   - id: deep-dive
 *     at: 2026-12-02T18:00:00+05:30
 *     thread: true
 *     text: |
 *       Long text that gets split into a thread...
 */
export interface QueueItem {
  id: string;
  at: string; // ISO 8601 with timezone
  text: string;
  thread?: boolean;
  status?: "pending" | "posted" | "failed";
  posted_at?: string;
  urls?: string[];
  error?: string;
  /** Also post to these networks after X: bluesky, linkedin. */
  also?: string[];
  also_urls?: Record<string, string>;
  also_errors?: Record<string, string>;
  /** Where the autopilot got the material (release, inbox, linkedin…). */
  source?: string;
}

export interface QueueFile {
  posts: QueueItem[];
}

export function loadQueue(path: string): QueueFile {
  if (!existsSync(path)) return { posts: [] };
  const parsed = YAML.parse(readFileSync(path, "utf8")) as Partial<QueueFile> | null;
  const posts = (parsed?.posts ?? []).map((p) => ({ ...p, status: p.status ?? "pending" }));
  for (const p of posts) {
    if (!p.id || !p.at || !p.text) throw new Error(`Queue item missing id/at/text: ${JSON.stringify(p)}`);
    if (Number.isNaN(Date.parse(p.at))) throw new Error(`Queue item "${p.id}" has invalid date: ${p.at}`);
  }
  return { posts };
}

export function saveQueue(path: string, q: QueueFile): void {
  writeFileSync(path, YAML.stringify(q, { lineWidth: 0 }));
}

export function addToQueue(
  path: string,
  item: { text: string; at: string; thread?: boolean; id?: string; also?: string[] },
): QueueItem {
  if (Number.isNaN(Date.parse(item.at))) throw new Error(`Invalid date: ${item.at}`);
  const q = loadQueue(path);
  const id = item.id ?? randomUUID().slice(0, 8);
  if (q.posts.some((p) => p.id === id)) throw new Error(`Queue already has an item with id "${id}"`);
  const entry: QueueItem = { id, at: item.at, text: item.text, thread: item.thread, status: "pending" };
  if (item.also?.length) entry.also = item.also;
  q.posts.push(entry);
  q.posts.sort((a, b) => Date.parse(a.at) - Date.parse(b.at));
  saveQueue(path, q);
  return entry;
}

export function dueItems(q: QueueFile, now = new Date()): QueueItem[] {
  return q.posts.filter((p) => p.status === "pending" && Date.parse(p.at) <= now.getTime());
}

/** Publish all due items, mark them in the file, and return a report. */
export async function runQueue(
  path: string,
  client: XClient,
  now = new Date(),
): Promise<{ posted: QueueItem[]; failed: QueueItem[] }> {
  const q = loadQueue(path);
  const due = dueItems(q, now);
  const posted: QueueItem[] = [];
  const failed: QueueItem[] = [];

  for (const item of due) {
    try {
      let result: PostedTweet[];
      const posts = item.thread ? splitThread(item.text, { maxLength: client.maxLength }) : [item.text.trim()];
      if (item.thread) {
        result = await client.thread(posts);
      } else {
        result = [await client.post(posts[0])];
      }
      item.status = "posted";
      item.posted_at = now.toISOString();
      item.urls = result.map((r) => r.url);
      delete item.error;
      if (item.also?.length) {
        // X succeeded; extra networks are best-effort and recorded per network.
        const extra = await crossPost(item.also, posts, client.dryRun);
        const urls = Object.fromEntries(extra.filter((r) => r.url).map((r) => [r.network, r.url!]));
        const errs = Object.fromEntries(extra.filter((r) => r.error).map((r) => [r.network, r.error!]));
        if (Object.keys(urls).length) item.also_urls = urls;
        if (Object.keys(errs).length) item.also_errors = errs;
      }
      posted.push(item);
    } catch (err) {
      item.status = "failed";
      item.error = err instanceof Error ? err.message : String(err);
      failed.push(item);
    }
  }

  // Dry runs never write back, so previews don't consume the queue.
  if (due.length && !client.dryRun) saveQueue(path, q);
  return { posted, failed };
}
