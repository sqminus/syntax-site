# syntax-site — Repository Agent Contract

- **Spec & DONE:** `~/Obsidian/dasvault/brain/projects/syntax/spec.md` and `DONE.md`
- **Archetype:** `web-site` (see `~/github/dev/.agents/skills/das-pm/archetypes/web-site.md`)
- **Base Branch:** `main`
- **Trust Level:** `T1` (local edits, verification, branch & PR; human merges and deploys)
- **Stack:** Pure static HTML / CSS / JS deployed via GitHub Pages (`CNAME`, `.nojekyll`, `en` root + `zh/` mirror)

## Verification Tiers

- **L0 (Inner loop, `<5s`):** `python3 scripts/check_site.py` (`node --check site.js`, HTML/format lint, internal links, sitemap and JSON-LD) and `python3 scripts/run_checks.py`
- **L1 (PR gate, `<2m`):** Local static preview (`python3 -m http.server 4173`) checking desktop + mobile viewport, EN/`zh/` parity, `sitemap.xml` / JSON-LD / broken asset links. GitHub Actions job `build` runs the L0 commands on every pull request.
- **L2 (Release gate):** Live GitHub Pages smoke check after human merges to `main`

## Protected Areas & Redlines

- Never commit secrets, `.env`, or unrelated personal data.
- Never modify `CNAME`, `.well-known/`, DNS, or GitHub Pages deploy settings without explicit human approval.
- Keep marketing claims, pricing, and feature copy strictly aligned with `brain/projects/syntax/spec.md` (open-source SDK, CLI and MCP + free iOS/Android clients with optional paid `Syntax Pro`).
- Never force-push `main`, bypass branch protection, or publish externally without human approval.

## verify-syntax-site

Run both L0 checks: `python3 scripts/check_site.py` and `python3 scripts/run_checks.py`.
Run `.agents/skills/verify-syntax-site/scripts/verify-syntax-site.sh` for Chromium L1.
For manual runs use `V=.agents/skills/verify-syntax-site/scripts`, then
`"$V/launch.sh"`, `"$V/doctor.sh"`, `"$V/drive.sh"` and `"$V/cleanup.sh"`.
Keep screenshots and summary.json in the printed ignored evidence directory.
Cursor and Claude link to the canonical skill under `.agents/skills/`.

Apply `/maintain-verification-skill` whenever pages or journeys change.
Update the feature maps and drive checks in the same change, then rerun both gates.
