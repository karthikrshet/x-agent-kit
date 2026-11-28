/**
 * Cross-posting: after a queue item is posted to X, optionally post it to
 * Bluesky and LinkedIn too (queue field `also: [bluesky, linkedin]`).
 *
 * Bluesky: BLUESKY_HANDLE + BLUESKY_APP_PASSWORD (Settings → App passwords).
 * LinkedIn: LINKEDIN_ACCESS_TOKEN (scope w_member_social) + LINKEDIN_AUTHOR_URN (urn:li:person:…).
 */

export type Network = "bluesky" | "linkedin";
export const NETWORKS: Network[] = ["bluesky", "linkedin"];

type Fetch = typeof fetch;
let fetchImpl: Fetch = (...args) => fetch(...args);
/** For tests: swap the HTTP client. */
export function setFetch(f: Fetch) {
  fetchImpl = f;
}

export interface CrossPostResult {
  network: Network;
  url?: string;
  error?: string;
}

const BLUESKY_LIMIT = 300;
const LINKEDIN_LIMIT = 3000;
const NUMBERING = /\s\d+\/\d+$/;

export function graphemes(s: string): number {
  const Seg = (Intl as any).Segmenter;
  return Seg ? [...new Seg(undefined, { granularity: "grapheme" }).segment(s)].length : [...s].length;
}

/** Bluesky needs explicit link facets with UTF-8 byte offsets. */
export function linkFacets(text: string) {
  const enc = new TextEncoder();
  const facets: any[] = [];
  for (const m of text.matchAll(/https?:\/\/[^\s)]+/g)) {
    const start = enc.encode(text.slice(0, m.index)).length;
    facets.push({
      index: { byteStart: start, byteEnd: start + enc.encode(m[0]).length },
      features: [{ $type: "app.bsky.richtext.facet#link", uri: m[0] }],
    });
  }
  return facets;
}

async function json(res: Response) {
  const body = await res.text();
  if (!res.ok) throw new Error(`HTTP ${res.status}: ${body.slice(0, 200)}`);
  return body ? JSON.parse(body) : {};
}

export async function postBluesky(posts: string[], env = process.env): Promise<string> {
  const handle = env.BLUESKY_HANDLE, password = env.BLUESKY_APP_PASSWORD;
  if (!handle || !password) throw new Error("Set BLUESKY_HANDLE and BLUESKY_APP_PASSWORD");
  const tooLong = posts.find((p) => graphemes(p) > BLUESKY_LIMIT);
  if (tooLong) throw new Error(`A post is over Bluesky's ${BLUESKY_LIMIT}-character limit`);
  const service = env.BLUESKY_SERVICE ?? "https://bsky.social";
  const session = await json(
    await fetchImpl(`${service}/xrpc/com.atproto.server.createSession`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ identifier: handle, password }),
    }),
  );
  let root: { uri: string; cid: string } | undefined, parent: typeof root;
  for (const text of posts) {
    const record: any = { $type: "app.bsky.feed.post", text, createdAt: new Date().toISOString() };
    const facets = linkFacets(text);
    if (facets.length) record.facets = facets;
    if (root && parent) record.reply = { root, parent };
    const out = await json(
      await fetchImpl(`${service}/xrpc/com.atproto.repo.createRecord`, {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: `Bearer ${session.accessJwt}` },
        body: JSON.stringify({ repo: session.did, collection: "app.bsky.feed.post", record }),
      }),
    );
    parent = { uri: out.uri, cid: out.cid };
    root = root ?? parent;
  }
  const rkey = root!.uri.split("/").pop();
  return `https://bsky.app/profile/${session.handle ?? handle}/post/${rkey}`;
}

export async function postLinkedIn(posts: string[], env = process.env): Promise<string> {
  const token = env.LINKEDIN_ACCESS_TOKEN, author = env.LINKEDIN_AUTHOR_URN;
  if (!token || !author) throw new Error("Set LINKEDIN_ACCESS_TOKEN and LINKEDIN_AUTHOR_URN");
  // LinkedIn has no threads: join the posts into one, without the " 1/n" counters.
  const text = posts.map((p) => p.replace(NUMBERING, "")).join("\n\n");
  if (text.length > LINKEDIN_LIMIT) throw new Error(`Post is over LinkedIn's ${LINKEDIN_LIMIT}-character limit`);
  const res = await fetchImpl("https://api.linkedin.com/v2/ugcPosts", {
    method: "POST",
    headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json", "X-Restli-Protocol-Version": "2.0.0" },
    body: JSON.stringify({
      author,
      lifecycleState: "PUBLISHED",
      specificContent: { "com.linkedin.ugc.ShareContent": { shareCommentary: { text }, shareMediaCategory: "NONE" } },
      visibility: { "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC" },
    }),
  });
  await json(res);
  const urn = res.headers.get("x-restli-id") ?? "";
  return urn ? `https://www.linkedin.com/feed/update/${urn}/` : "https://www.linkedin.com/feed/";
}

/** Post to each extra network; one network failing never affects the others or X. */
export async function crossPost(networks: string[], posts: string[], dryRun: boolean, env = process.env): Promise<CrossPostResult[]> {
  const out: CrossPostResult[] = [];
  for (const n of networks) {
    if (!NETWORKS.includes(n as Network)) {
      out.push({ network: n as Network, error: `Unknown network "${n}" (use bluesky or linkedin)` });
      continue;
    }
    const network = n as Network;
    if (dryRun) {
      out.push({ network, url: `https://${network}.example/dry-run` });
      continue;
    }
    try {
      const url = network === "bluesky" ? await postBluesky(posts, env) : await postLinkedIn(posts, env);
      out.push({ network, url });
    } catch (err) {
      out.push({ network, error: err instanceof Error ? err.message : String(err) });
    }
  }
  return out;
}
