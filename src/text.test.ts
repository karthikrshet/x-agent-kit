import { describe, it, expect } from "vitest";
import { splitThread, weightedLength, isValidPost } from "./text.js";

describe("weightedLength", () => {
  it("counts URLs as 23", () => {
    expect(weightedLength("https://github.com/karthikrshet/x-agent-kit/blob/main/README.md")).toBe(23);
  });
  it("counts emoji as 2", () => {
    expect(weightedLength("🚀")).toBe(2);
  });
});

describe("splitThread", () => {
  it("keeps short text as one post without numbering", () => {
    expect(splitThread("hello world")).toEqual(["hello world"]);
  });

  it("respects explicit --- breaks", () => {
    const out = splitThread("one\n---\ntwo\n---\nthree");
    expect(out).toEqual(["one 1/3", "two 2/3", "three 3/3"]);
  });

  it("splits long text so every post fits", () => {
    const long = Array.from({ length: 40 }, (_, i) => `Sentence number ${i} explains something useful.`).join(" ");
    const out = splitThread(long);
    expect(out.length).toBeGreaterThan(1);
    for (const p of out) expect(isValidPost(p)).toBe(true);
    expect(out.at(-1)).toMatch(new RegExp(`${out.length}/${out.length}$`));
  });

  it("splits a giant single word-run without exceeding limits", () => {
    const words = Array.from({ length: 200 }, () => "word").join(" ");
    for (const p of splitThread(words, { numbering: false })) expect(weightedLength(p) <= 280).toBe(true);
  });

  it("never breaks a URL", () => {
    const url = "https://example.com/a/very/long/path/that/should/stay/intact";
    const text = `${"filler text here. ".repeat(20)}${url} ${"more text. ".repeat(10)}`;
    expect(splitThread(text).some((p) => p.includes(url))).toBe(true);
  });
});
