---
name: syntax-import-export
description: Import workouts from Strong, Hevy, FitNotes, JEFIT, Liftin', Garmin, Apple Health, Notion, Excel, or plain notes into a Syntax Markdown vault, and export vault data to backups, CSV, or JSON with strict validation and reconciliation.
---

# Syntax Import & Export Skill

Import workouts from Strong B/C/D or Hevy English UTF-8 CSVs with the deterministic `syntax-import` CLI. Convert any other source into `.workout.md` files and gate them with `syntax validate --strict --json`. Export directly from the plain-Markdown vault or via `syntax` JSON commands—there is no `syntax export` subcommand.

## Choose Your Path

| Task | Source / Goal | Path |
| --- | --- | --- |
| Import | Strong B/C/D or Hevy (English UTF-8 CSV) | Run `syntax-import` (deterministic CLI) |
| Import | Strong A, FitNotes, JEFIT, Liftin', Garmin, Apple Health, Notion, Excel, notes | Convert to `.workout.md` + `syntax validate --strict --json` |
| Export | Backup, Obsidian, or Git archive | Copy or `git archive` the vault folder |
| Export | Quick analytics JSON | Run `syntax summary`, `history`, `pr`, `exercises` with `--json` |
| Export | Lossless CSV (Excel/Strong/Hevy) or full JSON | Parse `workouts/*.workout.md` and write outside the vault |

## Safety Rules (Non-Negotiable)

1. **Never overwrite history.** Never overwrite existing files under `workouts/` without showing a diff and getting explicit user confirmation.
2. **Never guess timezone or units.** If the source omits timezone or weight/distance units, ask the user before converting.
3. **Validate every import.** Always run `syntax validate --strict --json` after importing and require 0 errors and 0 warnings.
4. **Reconcile counts.** Count sessions and sets before and after every import or export and report exact numbers to the user.

## 1. Deterministic Import (`syntax-import`)

`syntax-import` lives in the `syntax-workout-sdk` repository (`crates/import`), **not** inside the `syntax` CLI. Build or run it with Cargo:

```bash
cargo build --release -p syntax-workout-import --features cli --bin syntax-import
# or run directly:
cargo run -p syntax-workout-import --features cli --bin syntax-import -- <subcommand>
```

### Supported CSV Layouts (English UTF-8 Only)

`--tz <IANA_TZ>` (IANA timezone name, e.g. `Europe/London`, `America/New_York`, `Asia/Shanghai`) is always required.

| Layout | Format | Unit Flags (`--weight-unit <kg\|lbs>`, `--distance-unit <km\|mi\|m>`) |
| --- | --- | --- |
| Strong B | `,` delimiter, 12 columns | **Required** (must pass both) |
| Strong D | `,` delimiter, 10 columns | **Required** (must pass both) |
| Strong C | `;` delimiter, 13 columns (fixed `kg`/`m`) | **Forbidden** (passing them errors) |
| Hevy | `,` delimiter, 14 columns (units in headers) | **Forbidden** (passing them errors) |
| Strong A | Has `Weight Unit` + `Distance Unit` columns | **Unsupported** (`UnsupportedLayout`) — use Section 2 |

### Exact Safe Sequence

Run these four subcommands in order:

```bash
# 1. Identify layout, delimiter, and BOM (byte order mark)
syntax-import detect <FILE>

# 2. Verify lossless round-trip without writing files
syntax-import roundtrip <FILE> --tz <IANA_TZ> [--weight-unit <kg|lbs>] [--distance-unit <km|mi|m>]

# 3. Preview counts, planned paths, and conflicts (exits 1 if conflicts exist)
syntax-import plan <FILE> --tz <IANA_TZ> [--weight-unit <kg|lbs>] [--distance-unit <km|mi|m>] --out <VAULT_DIR> --dry-run

# 4. Execute atomic import
syntax-import plan <FILE> --tz <IANA_TZ> [--weight-unit <kg|lbs>] [--distance-unit <km|mi|m>] --out <VAULT_DIR>
```

- Step 4 writes `workouts/YYYY-MM-DD_HHMMSS.workout.md` and `.syntax/imports/<batch_id>/manifest.json`. It never overwrites existing files, refuses symlinks, is idempotent on re-runs, and skips cross-source duplicates only when `source` differs, workout title and date match, and local start times are `< 120` seconds apart.
- Run `syntax validate <VAULT_DIR> --strict --json` and report before/after session and set counts.
- **Exercise names:** `syntax-import` keeps CSV exercise names verbatim rather than remapping to `exercises.json`. Offer an optional post-import name audit against `syntax exercises --json`, and never rewrite imported history without explicit approval.

## 2. Import from Any Other Source

Use this workflow for Strong A, FitNotes, JEFIT, Liftin', Garmin, Apple Health, Notion, Excel, Apple Notes, or custom logs.

### Mandatory `.workout.md` Grammar

Files must pass `syntax validate --strict --json` with 0 errors and 0 warnings:

- **Encoding & line endings:** UTF-8 with consistent `\n` line endings (never mix `\n` and `\r\n`).
- **No YAML `---` frontmatter.** Put plain `key: value` metadata directly under `# YYYY-MM-DD Title` and **before** the first `## Exercise` heading. Standard keys: `started_at`, `timezone`, `ended_at`, `duration`, `source`, `import_id`, `status: finished`, optional `type: hybrid`.
- **Title:** Exactly one `# YYYY-MM-DD Title` heading per file using a real calendar date.
- **Notes:** Put workout notes (`> ...`) before the first `## `; put exercise notes (`> ...`) after `## Exercise`.
- **Exercise headings:** Use canonical names from `syntax exercises --json` (`## Exercise Name`). Never use `####` or numbered duplicates (`Run 1`).
- **Five valid set forms** (optional trailing annotations `@RPE<0..10>`, `*warmup*`, `"note"` may appear in any order, at most once each; canonical `syntax-import` order is `@RPE` `*warmup*` `"note"`):

  | Type | Valid Examples | Rule |
  | --- | --- | --- |
  | Strength / Bodyweight | `- 80kg × 5`, `- 185lbs × 5`, `- BW × 10` | Explicit `kg`/`lbs` (never singular `lb`); integer reps |
  | Cardio / Loaded Distance | `- 400m × 1:45`, `- 20m × 0:30 @100kg` | Unit required on `@weight` (`kg` or `lbs`, never `lb`) |
  | Distance only | `- 5km`, `- 400m` | Explicit distance unit |
  | Timed only | `- 60s`, `- 1:30` | Never `Nm`, `Nmin`, or `1h30m` (bare `30m` = 30 meters) |
  | Labeled | `- Pace: 5:30/km` | Allowed labels: `distance`, `pace`, `target`, `time`, `duration` |

- **Hard traps to avoid:**
  - Singular `lb` fails — always use `lbs` or `kg` (`185lbs × 5`, `@100lbs`).
  - Empty `""` or inner `"` inside `"note"` fails — strip or replace inner quotes with `'`.
  - Empty metadata values (`key:` with nothing after `:`) fail — omit empty keys.
  - No leading-dot decimals (`.5`), negative numbers, rep ranges (`8-12`), `@RIR`, `%` loads, `[x]` checkboxes, or `weight × distance` (`100kg × 50m`).

#### Minimal Valid `.workout.md` Example

```markdown
# 2026-04-12 Lower & HYROX Brick
started_at: 2026-04-12T08:15:00+01:00
timezone: Europe/London
ended_at: 2026-04-12T09:05:00+01:00
duration: 50min
source: fitnotes
import_id: fitnotes-2026-04-12-lower-hyrox-brick
status: finished
type: hybrid

> Felt strong after 8h sleep.

## Barbell Full Squat
> Belt on for working sets.
- 60kg × 5 *warmup*
- 100kg × 5 @RPE8 "paused"

## Sled Push
- 20m × 0:30 @100kg

## Running
- 1000m × 4:25
```

### Mandatory Conversion Workflow

1. **Inspect & confirm:** Read the source file; confirm timezone, units, and ambiguous fields with the user.
2. **Map exercises:** Match names against `syntax exercises --json`. Add missing custom exercises via `syntax exercises add` only if the user approves.
3. **Deduplicate:** Generate a deterministic `import_id` (e.g. `<source>-<date>-<slug>`) and check `workouts/` for existing duplicates before writing.
4. **Stage, validate, copy:** Write converted files to a staging directory (or preview 1–2 files plus total counts), run `syntax validate --strict --json` on the staged vault until errors and warnings are both 0, then copy into `<vault>/workouts/YYYY-MM-DD_HHMMSS.workout.md` without overwriting existing files. Report before/after session and set counts.

## 3. Export from a Syntax Vault

`syntax` CLI has no `export` subcommand because the vault is already portable Markdown. Pick the path that matches the user's goal:

1. **Archive / Obsidian / Git / Backup:** Copy the vault directory or run `git archive`. Lossless by design.
2. **Quick Analytics JSON:** Run `syntax summary [--days N] --json`, `syntax history --exercise "<Name>" [--limit N] --json`, `syntax pr --json`, and `syntax exercises --json`. Note that `syntax history --exercise "<Name>" --json` defaults to `--limit 10` (pass `--limit N` for more; without `--exercise` it returns workout summaries only), normalizes strength and loaded-distance weights to `kg`, keeps other metrics in `set.raw`, and omits full notes and metadata.
3. **Lossless Full Export (CSV for Excel / Strong / Hevy, or Full JSON):** Read `workouts/*.workout.md` directly—or parse with `syntax-workout-markdown` (Rust)—and write output outside the vault (e.g. `./exports/`). Never modify `workouts/` during export. Verify all-time session count and working-set (non-warmup) count against `syntax summary --json` (omit `--days`, which filters out undated workouts), and reconcile total sets (working + warmup) directly against the parsed `.workout.md` files.
