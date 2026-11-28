import { describe, it, expect } from "vitest";
import { formatReleasePost, extractHighlights } from "./release.js";
import { weightedLength } from "./text.js";

const notes = `## What's Changed
* Add --json flag to export by @alice in https://github.com/o/r/pull/12
* Fix crash on empty config (#13)
* **New:** [Dark mode](https://example.com) support
* chore: bump deps

**Full Changelog**: https://github.com/o/r/compare/v1.0.0...v1.1.0`;

describe("release", () => {
  it("extracts clean highlights from GitHub auto-generated notes", () => {
    const h = extractHighlights(notes);
    expect(h[0]).toBe("Add --json flag to export");
    expect(h[1]).toBe("Fix crash on empty config");
    expect(h[2]).toBe("New: Dark mode support");
  });

  it("formats a post that fits", () => {
    const text = formatReleasePost({ repo: "o/r", tag: "v1.1.0", url: "https://github.com/o/r/releases/tag/v1.1.0", body: notes });
    expect(text).toContain("r v1.1.0 is out");
    expect(text).toContain("• Add --json flag");
    expect(weightedLength(text)).toBeLessThanOrEqual(280);
  });

  it("drops highlights until it fits", () => {
    const body = Array.from({ length: 10 }, (_, i) => `- ${"Very long highlight text ".repeat(4)}${i}`).join("\n");
    const text = formatReleasePost({ repo: "o/r", tag: "v2", url: "https://x.y/z", body });
    expect(weightedLength(text)).toBeLessThanOrEqual(280);
  });
});
