---
name: x-release-announcer
description: Announce a new version of an open-source project on X from its GitHub release notes or CHANGELOG. Use when the user ships a release, tags a version, or asks to "announce v1.2".
---

# X Release Announcer

Raw changelogs make bad posts. Translate them into what users get.

## Process

1. **Get the notes.** From the user, the GitHub release page, or `CHANGELOG.md`. Note the repo (`owner/name`), tag and release URL.
2. **Pick 2–3 user-facing highlights.** Rewrite each as a benefit:
   - `feat: add --json flag to export cmd (#142)` → `Export to JSON with --json`
   - Skip chores, CI, dependency bumps, refactors and internal fixes unless a user would notice them.
3. **Draft a single post**:
   ```
   🚀 <project> <tag> is out

   • <highlight 1>
   • <highlight 2>
   • <highlight 3>

   <release url>
   ```
   For major releases (x.0.0) or big launches, offer a thread instead (use the x-thread-writer skill).
4. **Thank contributors.** If the release has first-time contributors and they have X handles the user knows, offer a reply post thanking them. Never guess handles.

## Tools (x-agent-kit MCP server)

- `x_release_post` gives a mechanical first draft from the notes. Improve it using the rules above.
- `x_count` checks length.
- After the user approves: `x_post`, or `x_queue_add` to schedule it for a good time (weekday mornings in the audience's timezone).

## Fully automated alternative

For hands-off announcements, point the user to the GitHub Action in this repo's README (`uses: karthikrshet/x-agent-kit@v1` with `mode: release`). It posts automatically on every published release.
