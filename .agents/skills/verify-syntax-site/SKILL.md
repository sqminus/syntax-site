---
name: verify-syntax-site
description: Verify the local Syntax static site in Chromium across English, Chinese, desktop and mobile before a PR or after changing pages.
---

Run from the repository root in any shell harness with Bash, Python 3,
Node and Python Playwright with Chromium. No editor integration is required.
Use an existing environment or provision Playwright with
`python3 -m pip install playwright` and `python3 -m playwright install chromium`.

Run `python3 scripts/check_site.py`, `python3 scripts/run_checks.py` and then
`.agents/skills/verify-syntax-site/scripts/verify-syntax-site.sh`.
The wrapper cleans up on exit. For individual steps set
`V=.agents/skills/verify-syntax-site/scripts` and use one session per clone.

1. **Launch** with `"$V/launch.sh"`. It prints the loopback URL, PID and unique evidence directory.
2. **Doctor** with `"$V/doctor.sh"`. Verify server identity, home response and a Chromium launch.
3. **Drive** with `"$V/drive.sh"`. Follow [the maps](features/README.md) for additional checks. The browser uses local fallback fonts to avoid a Google Fonts dependency.
4. **Evidence** lives in `.verify-syntax-site/evidence.*/`. Inspect summary.json for response URLs, statuses and errors, plus the four Pro screenshots. Report failures and the exact directory. Missing browser support is a failed verification.
5. **Cleanup** with `"$V/cleanup.sh"` even on failure. It checks the process token, stops the server, tests port reuse and removes run state. Keep evidence local.
