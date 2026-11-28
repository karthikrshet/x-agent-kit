import { describe, it, expect, beforeEach } from "vitest";
import { mkdtempSync, readFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { addToQueue, loadQueue, dueItems, runQueue } from "./queue.js";
import { XClient } from "./client.js";

let file: string;
beforeEach(() => {
  file = join(mkdtempSync(join(tmpdir(), "xq-")), "q.yaml");
});

describe("queue", () => {
  it("adds items sorted by time and rejects duplicate IDs", () => {
    addToQueue(file, { id: "b", text: "second", at: "2026-12-02T10:00:00Z" });
    addToQueue(file, { id: "a", text: "first", at: "2026-12-01T10:00:00Z" });
    expect(loadQueue(file).posts.map((p) => p.id)).toEqual(["a", "b"]);
    expect(() => addToQueue(file, { id: "a", text: "dup", at: "2026-12-03T10:00:00Z" })).toThrow();
  });

  it("rejects invalid dates", () => {
    expect(() => addToQueue(file, { text: "x", at: "tomorrow-ish" })).toThrow();
  });

  it("finds due items only", () => {
    addToQueue(file, { id: "past", text: "p", at: "2020-01-01T00:00:00Z" });
    addToQueue(file, { id: "future", text: "f", at: "2999-01-01T00:00:00Z" });
    expect(dueItems(loadQueue(file)).map((d) => d.id)).toEqual(["past"]);
  });

  it("dry run posts due items but does not modify the file", async () => {
    addToQueue(file, { id: "past", text: "hello", at: "2020-01-01T00:00:00Z" });
    const before = readFileSync(file, "utf8");
    const res = await runQueue(file, new XClient({ dryRun: true }));
    expect(res.posted.map((p) => p.id)).toEqual(["past"]);
    expect(readFileSync(file, "utf8")).toBe(before);
  });

  it("posts threads as a reply chain in dry run", async () => {
    addToQueue(file, { id: "t", text: "one\n---\ntwo\n---\nthree", thread: true, at: "2020-01-01T00:00:00Z" });
    const res = await runQueue(file, new XClient({ dryRun: true }));
    expect(res.posted[0].urls).toHaveLength(3);
  });

  it("marks too-long posts as failed", async () => {
    addToQueue(file, { id: "long", text: "x".repeat(400), at: "2020-01-01T00:00:00Z" });
    const res = await runQueue(file, new XClient({ dryRun: true }));
    expect(res.failed[0].error).toMatch(/max 280/);
  });
});

describe("queue cross-posting", () => {
  it("records extra network results without affecting the X post", async () => {
    const file = join(mkdtempSync(join(tmpdir(), "xq-")), "q.yaml");
    addToQueue(file, { id: "x", text: "hello all", at: "2020-01-01T00:00:00Z", also: ["bluesky", "linkedin"] });
    const res = await runQueue(file, new XClient({ dryRun: true }));
    expect(res.posted[0].also_urls).toEqual({ bluesky: "https://bluesky.example/dry-run", linkedin: "https://linkedin.example/dry-run" });
  });
});

describe("thread fallback", () => {
  it("reports posted and remaining posts when X refuses partway", async () => {
    const { ThreadError } = await import("./client.js");
    const c = new XClient({ dryRun: true });
    let n = 0;
    (c as any).post = async (t: string) => {
      if (++n === 2) throw new Error("403 reply not allowed");
      return { id: "1", text: t, url: "https://x.com/me/status/1" };
    };
    await expect(c.thread(["a", "b", "c"])).rejects.toBeInstanceOf(ThreadError);
    n = 0;
    try {
      await c.thread(["a", "b", "c"]);
    } catch (e: any) {
      expect(e.posted).toHaveLength(1);
      expect(e.remaining).toEqual(["b", "c"]);
      expect(e.message).toMatch(/Paste the remaining 2/);
    }
  });
});
