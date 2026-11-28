# Security Policy

## Supported versions

| Version | Supported |
|---|---|
| 0.2.x | ✅ |
| < 0.2 | ❌ |

## Reporting a vulnerability

**Do not open a public issue.** Use GitHub's [private vulnerability reporting](https://github.com/karthikrshet/x-agent-kit/security/advisories/new). You'll get a response within 72 hours.

## Keeping your X account safe

- Store X keys only in GitHub **Secrets**, your OS keychain (Claude Code plugin), or a local `.env` (git-ignored). Never in `x-queue.yaml` or workflow files.
- Use a separate X developer app per project so you can revoke keys independently.
- Start every new setup with `X_DRY_RUN=true`.
- The GitHub Action passes all user-controlled values (release notes, text) through environment variables, never inline `${{ }}` expressions, to prevent shell injection.
- The `x-compliance-reviewer` agent includes a secret-scanning check.
