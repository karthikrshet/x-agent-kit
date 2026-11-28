import { describe, it, expect } from "vitest";
import { formatPost, cutAtFold } from "./format.js";

const has = (r: ReturnType<typeof formatPost>, re: RegExp) => r.checks.some((c) => re.test(c.message));

describe("formatPost", () => {
  it("keeps a short post single and gives no errors", () => {
    const r = formatPost("Shipped dark mode in v1.2. Which theme do you code in?");
    expect(r.format).toBe("single");
    expect(r.checks.filter((c) => c.level === "error")).toHaveLength(0);
  });

  it("splits long text into a thread for basic and keeps it whole for premium", () => {
    const long = "A useful sentence about the project. ".repeat(30);
    expect(formatPost(long, "basic").format).toBe("thread");
    const p = formatPost(long, "premium");
    expect(p.format).toBe("long");
    expect(p.preview!.endsWith("…")).toBe(true);
  });

  it("refuses long format without Premium", () => {
    const r = formatPost("x ".repeat(400), "basic", "long");
    expect(r.format).toBe("thread");
    expect(has(r, /need X Premium/)).toBe(true);
  });

  it("flags what the ranking punishes", () => {
    const r = formatPost("Excited to share my repo https://github.com/a/b\n---\nsecond\n---\nthird #a #b #c RT if you agree");
    expect(has(r, /Weak opener/)).toBe(true);
    expect(has(r, /Link in the first post/)).toBe(true);
    expect(has(r, /hashtags/)).toBe(true);
    expect(has(r, /Engagement bait/)).toBe(true);
    expect(has(formatPost("𝗕𝗼𝗹𝗱 claim here"), /screen readers/)).toBe(true);
  });

  it("checks skimmability of premium long posts", () => {
    const wall = "word ".repeat(200);
    const r = formatPost(wall, "premium");
    expect(has(r, /Break paragraphs/)).toBe(true);
    expect(cutAtFold("short")).toBe("short");
  });
});

describe("format extras", () => {
  it("flags banned words as whole words and notes the link cost", () => {
    const r = formatPost("Our crypto-free launch https://x.y. Which part matters most?", "basic", "auto", ["crypto", "free launch"]);
    expect(r.checks.some((c) => /"crypto"/.test(c.message))).toBe(true);
    expect(r.checks.some((c) => /\$0\.20/.test(c.message))).toBe(true);
    const ok = formatPost("Cryptography tips. What do you use?", "basic", "auto", ["crypto"]);
    expect(ok.checks.some((c) => /banned/.test(c.message))).toBe(false);
  });
});
