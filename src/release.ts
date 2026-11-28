import { weightedLength } from "./text.js";

export interface ReleaseInfo {
  repo: string; // owner/name
  tag: string;
  name?: string;
  body?: string; // release notes (markdown)
  url: string;
}

/**
 * Turn GitHub release notes into a short, human announcement.
 * Template placeholders: {repo} {name} {tag} {url} {highlights}
 */
export function formatReleasePost(
  rel: ReleaseInfo,
  template = "🚀 {name} {tag} is out!\n\n{highlights}\n\n{url}",
  maxLength = 280,
): string {
  const name = rel.name?.trim() && rel.name.trim() !== rel.tag ? rel.name.trim() : rel.repo.split("/").pop()!;
  const bullets = extractHighlights(rel.body ?? "");

  const render = (n: number) =>
    template
      .replaceAll("{repo}", rel.repo)
      .replaceAll("{name}", name)
      .replaceAll("{tag}", rel.tag)
      .replaceAll("{url}", rel.url)
      .replaceAll("{highlights}", bullets.slice(0, n).map((b) => `• ${b}`).join("\n"))
      .replace(/\n{3,}/g, "\n\n")
      .trim();

  // Drop highlights until it fits.
  for (let n = Math.min(bullets.length, 4); n >= 0; n--) {
    const text = render(n);
    if (weightedLength(text) <= maxLength) return text;
  }
  return render(0);
}

/** Pull bullet points from markdown release notes, stripping PR noise. */
export function extractHighlights(md: string): string[] {
  return md
    .split("\n")
    .map((l) => l.trim())
    .filter((l) => /^[-*+]\s+/.test(l))
    .map((l) =>
      l
        .replace(/^[-*+]\s+/, "")
        .replace(/\s+by @[\w-]+ in https?:\/\/\S+/g, "") // GitHub auto-notes suffix
        .replace(/\(#\d+\)/g, "")
        .replace(/\[([^\]]+)\]\([^)]+\)/g, "$1")
        .replace(/[*_`]/g, "")
        .trim(),
    )
    .filter((l) => l.length > 3 && !/^(full changelog|new contributors)/i.test(l))
    .map((l) => (l.length > 90 ? `${l.slice(0, 87)}...` : l));
}
