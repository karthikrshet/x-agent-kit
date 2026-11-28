import { describe, it, expect, beforeEach } from "vitest";
import { crossPost, linkFacets, postBluesky, postLinkedIn, setFetch, graphemes } from "./networks.js";

type Call = { url: string; body: any; headers: Record<string, string> };
let calls: Call[] = [];

function mock(responder: (url: string, n: number) => { status?: number; json?: any; headers?: Record<string, string> }) {
  calls = [];
  setFetch((async (url: any, init: any) => {
    calls.push({ url: String(url), body: init?.body ? JSON.parse(init.body) : undefined, headers: init?.headers ?? {} });
    const r = responder(String(url), calls.length);
    return new Response(JSON.stringify(r.json ?? {}), { status: r.status ?? 200, headers: r.headers });
  }) as any);
}

const env = { BLUESKY_HANDLE: "me.bsky.social", BLUESKY_APP_PASSWORD: "pw", LINKEDIN_ACCESS_TOKEN: "t", LINKEDIN_AUTHOR_URN: "urn:li:person:abc" } as any;

describe("networks", () => {
  beforeEach(() => (calls = []));

  it("posts a Bluesky thread as a reply chain with link facets", async () => {
    let n = 0;
    mock((url) =>
      url.endsWith("createSession")
        ? { json: { accessJwt: "jwt", did: "did:plc:me", handle: "me.bsky.social" } }
        : { json: { uri: `at://did:plc:me/app.bsky.feed.post/rk${++n}`, cid: `c${n}` } },
    );
    const url = await postBluesky(["First post", "Try it: https://github.com/me/lib"], env);
    expect(url).toBe("https://bsky.app/profile/me.bsky.social/post/rk1");
    const second = calls[2].body.record;
    expect(second.reply.root.uri).toContain("rk1");
    expect(second.facets[0].features[0].uri).toBe("https://github.com/me/lib");
    expect(calls[1].headers.Authorization).toBe("Bearer jwt");
  });

  it("joins a thread into one LinkedIn post without the 1/n counters", async () => {
    mock(() => ({ status: 201, json: {}, headers: { "x-restli-id": "urn:li:share:123" } }));
    const url = await postLinkedIn(["Hook here 1/2", "Details here 2/2"], env);
    expect(url).toBe("https://www.linkedin.com/feed/update/urn:li:share:123/");
    expect(calls[0].body.specificContent["com.linkedin.ugc.ShareContent"].shareCommentary.text).toBe("Hook here\n\nDetails here");
    expect(calls[0].body.author).toBe("urn:li:person:abc");
  });

  it("isolates failures per network and supports dry run", async () => {
    mock((url) => (url.includes("linkedin") ? { status: 401, json: { message: "bad token" } } : { json: { accessJwt: "j", did: "d", handle: "h" } }));
    const res = await crossPost(["linkedin", "myspace"], ["hello"], false, env);
    expect(res[0].error).toMatch(/401/);
    expect(res[1].error).toMatch(/Unknown network/);
    const dry = await crossPost(["bluesky", "linkedin"], ["hello"], true, env);
    expect(dry.every((r) => r.url?.includes("dry-run"))).toBe(true);
  });

  it("checks Bluesky's limit and computes UTF-8 byte offsets", async () => {
    await expect(postBluesky(["x".repeat(301)], env)).rejects.toThrow(/300/);
    expect(graphemes("👍🏽ok")).toBe(3);
    expect(linkFacets("é https://a.b")[0].index).toEqual({ byteStart: 3, byteEnd: 14 });
  });
});
