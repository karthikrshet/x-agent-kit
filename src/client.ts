import { TwitterApi, type TweetV2PostTweetResult } from "twitter-api-v2";
import { isValidPost, weightedLength } from "./text.js";
import { LIMITS, tierFromEnv, type Tier } from "./playbook.js";

export interface PostedTweet {
  id: string;
  text: string;
  url: string;
}

/** A thread stopped partway: `posted` went out; paste `remaining` as replies to the last one. */
export class ThreadError extends Error {
  constructor(
    readonly posted: PostedTweet[],
    readonly remaining: string[],
    reason: string,
  ) {
    super(
      `Thread stopped after ${posted.length}/${posted.length + remaining.length} posts: ${reason}. ` +
        (posted.length ? `Paste the remaining ${remaining.length} post(s) as replies to ${posted[posted.length - 1].url}.` : ""),
    );
    this.name = "ThreadError";
  }
}

export interface XClientConfig {
  appKey?: string;
  appSecret?: string;
  accessToken?: string;
  accessSecret?: string;
  bearerToken?: string;
  dryRun?: boolean;
  maxLength?: number;
  /** basic: 280 per post · premium: up to 25,000 per post. */
  tier?: Tier;
}

export function configFromEnv(env = process.env): XClientConfig {
  return {
    appKey: env.X_API_KEY,
    appSecret: env.X_API_SECRET,
    accessToken: env.X_ACCESS_TOKEN,
    accessSecret: env.X_ACCESS_SECRET,
    bearerToken: env.X_BEARER_TOKEN,
    dryRun: ["1", "true", "yes"].includes((env.X_DRY_RUN ?? "").toLowerCase()),
    tier: tierFromEnv(env),
    // X_MAX_LENGTH overrides the tier's limit (e.g. for testing).
    maxLength: env.X_MAX_LENGTH ? Number(env.X_MAX_LENGTH) : LIMITS[tierFromEnv(env)],
  };
}

/**
 * Thin wrapper around the X API v2 with:
 *  - dry-run mode (no network, fake IDs) for testing and CI previews
 *  - length validation using X's weighted counting
 *  - thread posting as a reply chain
 */
export class XClient {
  private rw?: TwitterApi;
  private ro?: TwitterApi;
  private username?: string;
  readonly dryRun: boolean;
  readonly maxLength: number;
  readonly tier: Tier;
  private fakeId = 1_000_000;

  constructor(private cfg: XClientConfig) {
    this.dryRun = !!cfg.dryRun;
    this.tier = cfg.tier ?? "basic";
    this.maxLength = cfg.maxLength ?? LIMITS[this.tier];
    if (cfg.appKey && cfg.appSecret && cfg.accessToken && cfg.accessSecret) {
      this.rw = new TwitterApi({
        appKey: cfg.appKey,
        appSecret: cfg.appSecret,
        accessToken: cfg.accessToken,
        accessSecret: cfg.accessSecret,
      });
    }
    if (cfg.bearerToken) this.ro = new TwitterApi(cfg.bearerToken);
  }

  private writer(): TwitterApi {
    if (!this.rw) {
      throw new Error(
        "Missing X user credentials. Set X_API_KEY, X_API_SECRET, X_ACCESS_TOKEN, X_ACCESS_SECRET (or X_DRY_RUN=true).",
      );
    }
    return this.rw;
  }

  private reader(): TwitterApi {
    const r = this.ro ?? this.rw;
    if (!r) throw new Error("Missing X credentials. Set X_BEARER_TOKEN or user credentials.");
    return r;
  }

  private assertLength(text: string) {
    if (!isValidPost(text, this.maxLength)) {
      throw new Error(
        `Post is ${weightedLength(text)} weighted chars (max ${this.maxLength}) or empty. Use post_thread to split it.`,
      );
    }
  }

  async me(): Promise<{ id: string; username: string; name: string }> {
    if (this.dryRun) return { id: "0", username: "dry_run", name: "Dry Run" };
    const { data } = await this.writer().v2.me();
    this.username = data.username;
    return { id: data.id, username: data.username, name: data.name };
  }

  private async urlFor(id: string): Promise<string> {
    if (this.dryRun) return `https://x.com/dry_run/status/${id}`;
    if (!this.username) await this.me();
    return `https://x.com/${this.username}/status/${id}`;
  }

  async post(text: string, opts: { replyTo?: string; quote?: string } = {}): Promise<PostedTweet> {
    this.assertLength(text);
    if (this.dryRun) {
      const id = String(this.fakeId++);
      return { id, text, url: await this.urlFor(id) };
    }
    const payload: Parameters<TwitterApi["v2"]["tweet"]>[0] = { text };
    if (opts.replyTo) payload.reply = { in_reply_to_tweet_id: opts.replyTo };
    if (opts.quote) payload.quote_tweet_id = opts.quote;
    const res: TweetV2PostTweetResult = await this.writer().v2.tweet(payload);
    return { id: res.data.id, text: res.data.text, url: await this.urlFor(res.data.id) };
  }

  /**
   * Post a list of texts as a reply chain. If X refuses a post partway (e.g. API reply limits),
   * it throws a ThreadError that lists what was posted and the remaining posts to paste by hand.
   */
  async thread(texts: string[], opts: { replyTo?: string } = {}): Promise<PostedTweet[]> {
    texts.forEach((t) => this.assertLength(t));
    const posted: PostedTweet[] = [];
    let parent = opts.replyTo;
    for (const [i, t] of texts.entries()) {
      try {
        const p = await this.post(t, { replyTo: parent });
        posted.push(p);
        parent = p.id;
      } catch (err) {
        throw new ThreadError(posted, texts.slice(i), err instanceof Error ? err.message : String(err));
      }
    }
    return posted;
  }

  async delete(id: string): Promise<boolean> {
    if (this.dryRun) return true;
    const res = await this.writer().v2.deleteTweet(id);
    return res.data.deleted;
  }

  async searchRecent(query: string, max = 10) {
    if (this.dryRun) return [];
    const res = await this.reader().v2.search(query, {
      max_results: Math.min(Math.max(max, 10), 100),
      "tweet.fields": ["created_at", "public_metrics", "author_id"],
    });
    return (res.tweets ?? []).slice(0, max);
  }

  async mentions(max = 20) {
    if (this.dryRun) return [];
    const me = await this.me();
    const res = await this.writer().v2.userMentionTimeline(me.id, {
      max_results: Math.min(Math.max(max, 5), 100),
      "tweet.fields": ["created_at", "public_metrics", "author_id", "conversation_id"],
    });
    return (res.tweets ?? []).slice(0, max);
  }

  async metrics(ids: string[]) {
    if (this.dryRun) return ids.map((id) => ({ id, text: "", public_metrics: null }));
    const res = await this.reader().v2.tweets(ids, { "tweet.fields": ["public_metrics", "created_at"] });
    return res.data ?? [];
  }
}
