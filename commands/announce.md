---
description: Draft an X announcement for the latest release of this repo
argument-hint: "[tag]"
---

Announce release $ARGUMENTS (default: the latest git tag) on X.

1. Find the release notes: `gh release view $ARGUMENTS` if `gh` is available, otherwise the matching section of CHANGELOG.md, otherwise `git log <previous-tag>..<tag> --oneline`.
2. Use the `x-release-announcer` skill to write a single post (offer a thread for major versions).
3. Check it with `x_count`, show it, and post (`x_post`) or schedule (`x_queue_add`) only after approval.
4. Remind the user that the GitHub Action (`mode: release`) can do this automatically for future releases.
