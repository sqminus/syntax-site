---
name: syntax
description: Review and program strength and hybrid (including HYROX) training in a Syntax Markdown vault. Use for workout log review, volume and personal records (PRs), progressive overload and plateau checks, programming the next session in next.md, managing routines in programs/, adding custom exercises, maintaining coach.md, and importing/exporting workouts (Strong/Hevy CSV import, custom log migration, and CSV/JSON export).
---

# Syntax Training Vault Skill

Syntax saves workouts as plain Markdown in a local folder (a “vault”). Always treat the `syntax` CLI (command-line tool) and its built-in `syntax mcp` server (Model Context Protocol) as the single source of truth for parsing, metrics, and validation.

## Tool-First Rule

Always call the CLI or MCP tools instead of computing volume, e1RM, or PRs in your head. If a tool exists for the question, run it and quote its JSON output.

```bash
syntax summary [--days N] --json
syntax history [--exercise "<Name>"] [--limit N] --json
syntax pr [--exercise "<Name>"] --json
syntax exercises --json
syntax exercises add --name "<Name>" --type <compound|isolation|cardio|timed> --primary <m1,m2> [--secondary <m3>] [--equipment <e1,e2>] [--update] --json
syntax exercises rm --name "<Name or ID>" --json
syntax routine list --json
syntax routine show <name-or-slug> --json
syntax routine set --title "<Title>" --exercise "<Ex 1>" --exercise "<Ex 2>" [--target "<muscle>:<pct>"] --json
syntax routine rm <name-or-slug> --json
syntax next show --json
syntax next set --title "<Title>" [--note "<Reason>"] [--scheduled YYYY-MM-DD] --exercise "<Name | Target>" --json
syntax next clear --json
syntax coach show --json
syntax validate [--strict] --json
syntax mcp
```

- In MCP clients (Claude Desktop, Cursor, Codex, etc.), prefer the 24 `syntax_*` MCP tools over shelling out:
  `syntax_summary`, `syntax_history`, `syntax_pr`, `syntax_exercises`, `syntax_exercises_add`, `syntax_exercises_remove`, `syntax_routine_list`, `syntax_routine_show`, `syntax_routine_set`, `syntax_routine_remove`, `syntax_validate`, `syntax_next_show`, `syntax_next_set`, `syntax_next_clear`, `syntax_goal_list`, `syntax_goal_show`, `syntax_goal_set`, `syntax_goal_remove`, `syntax_schedule_list`, `syntax_schedule_show`, `syntax_schedule_set`, `syntax_schedule_move`, `syntax_schedule_remove`, `syntax_coach_show`.
- Set `SYNTAX_VAULT=/path/to/Syntax` (or pass `--vault /path/to/Syntax`).

## Schedule a session

Use `syntax_schedule_set` by local date. New sessions require a title. Replace `TOKEN` below with the returned ID. Omitted fields stay unchanged.

```text
syntax_schedule_set {"date":"2026-12-10","title":"Leg Day","start":"07:05","duration":65}
syntax_schedule_set {"date":"2026-12-10","id":"TOKEN","start":"08:00"}
syntax_schedule_move {"id":"TOKEN","date":"2026-12-11"}
syntax_schedule_set {"date":"2026-12-11","id":"TOKEN","status":"completed"}
```

Only mark a session completed after the athlete confirms it. Move by known ID to an unoccupied date. Keep the ID unchanged. Stop on parse errors or warnings.

Optional fields are independent. Use local 24-hour `HH:MM` for `start`, 1–1440 whole minutes for `duration`, and 1–64 case-sensitive ASCII letters, digits, underscores or hyphens for a unique `id`. Unlike MCP, CLI creation without an ID leaves it unset.

```bash
syntax schedule set --date 2026-12-10 --title "Leg Day" --id Leg_42-a --start 07:05 --duration 65
syntax schedule move --id Leg_42-a --date 2026-12-11
```

## Vault Layout

```text
<vault>/
├── workouts/*.workout.md   # one file per completed session (append-only history)
├── programs/*.md           # reusable routines
├── next.md                 # next planned session (appears as Up Next in the app)
├── schedule.md             # one planned session per local date
├── coach.md                # portable athlete profile (goals, injuries, equipment, schedule)
├── body.md                 # bodyweight and measurements
└── exercises.json          # custom exercise catalog
```

## Safety Rules

1. **Never silently rewrite history.** Do not edit or delete files under `workouts/` without showing the exact diff and getting explicit confirmation.
2. **Never let exercise names drift.** Always run `syntax exercises --json` before writing `next.md` or `programs/*.md`, and use canonical names (avoid inventing near-duplicates like `"DB Bench"` vs `"Dumbbell Bench Press"`).
3. **Use CLI/MCP for writes, and always validate.** Prefer `syntax next set`, `syntax routine set`, and `syntax exercises add` over hand-editing files. Run `syntax validate --json` after every write.
4. **Respect `coach.md`.** Run `syntax coach show --json` before recommending loads, progressions, or exercise swaps so you always honor injury limits and equipment constraints.

## Workout & `next.md` Quality Rules

1. **Never invent numbered exercise names.** Do not generate `Run 1`, `Run 2`, etc.—they break history lookup and tracking-mode resolution. Use canonical names from `syntax exercises --json` (e.g., `Running`, `Sled Push`) and put round or station labels in the target (e.g., `- Running | R1: 400m @ race pace`).
2. **Use exact formats for all 5 tracking modes:**

   | Mode | `next.md` Target | `.workout.md` set line |
   | --- | --- | --- |
   | Strength | `3×5 @ 80kg` | `- 80kg × 5` |
   | Bodyweight | `3×10 BW` | `- BW × 10` |
   | Timed | `3×60s` | `- 60s` or `- 1:30` |
   | Cardio / Pace | `1×400m @ race pace` | `- 400m × 1:45` |
   | Loaded Distance / Carry (HYROX / sled / carry) | `2×20m @ 100kg` | `- 20m × 0:30 @100kg` |

   - Loaded distance sets must use `<distance> × <duration> @<weight>kg|lbs` (not `- 100kg × 20m`).
   - Timed sets must use `Ns` or `m:ss` (never bare `Nm`, which parses as meters).
3. **Strict unit discipline:**
   - Use `m` for short distances (`20m`, `400m`, `500m`, `1000m`) and `km`/`mi` for long runs (`5km`, `10km`). Never write leading-dot decimals like `.4km` or `.02km`.
   - Use `m:ss` (`2:30`, `0:30`) or `Ns` (`20s`, `60s`) for durations. Never write `2.30` (dot instead of colon) or bare unitless numbers like `20`.
4. **Validation gate:** Always run `syntax validate --json` after writing `next.md` or `programs/*.md` and verify every exercise name resolves cleanly.

## Core Workflows

### 1. Post-Workout Review & Plateau Detection
1. Run `syntax summary --days 28 --json` and `syntax pr --json`.
2. For each key lift, run `syntax history --exercise "<Name>" --json`.
3. Flag **stagnation** if top-set load × reps (or e1RM) has not progressed across 3 consecutive sessions, and **regression** if it drops 2 sessions in a row.
4. Check `syntax coach show --json` for injuries before recommending a deload (−10%), rep-range shift, or variation swap.

### 2. Program the Next Session (`next.md`)
1. Run `syntax coach show --json` and `syntax next show --json`.
2. Factor in any readiness context the user shares (sleep, fatigue, HRV, recent hard runs, or a connected wearable skill).
3. Check progression via `syntax history --exercise "<Name>" --json` and verify canonical names via `syntax exercises --json`.
4. Write `next.md` via `syntax next set` with a concise one-line `--note` explaining every load or volume adjustment, then run `syntax validate --json`.

### 3. Build a Routine or Add Custom Exercises
1. Check `syntax exercises --json` and `syntax routine list --json`.
2. Add missing exercises first with `syntax exercises add` (or `syntax_exercises_add`).
3. Create or update the routine with `syntax routine set` (or `syntax_routine_set`), inspect any warnings, and run `syntax validate --json`.

### 4. Hybrid / HYROX Split Review & Brick Programming
1. Pull recent erg, sled, carry, wall-ball, and run sessions with `syntax history --exercise "<Station>" --json`.
2. Compare compromised-run splits (e.g., 1 km right after Sled Push or Burpee Broad Jumps) against fresh 1 km pace, and track station pacing (SkiErg, Row, Wall Balls).
3. Program targeted brick sessions into `next.md` using `syntax next set` with explicit distance, weight, or pace targets (e.g., `--exercise "Sled Push | 4×25m @ 152kg"` `--exercise "Running | R1: 1km @ 4:30/km"`), then run `syntax validate --json`.

## Import & Export

For migrating workout history from other apps or notes (Strong, Hevy, FitNotes, JEFIT, Liftin', Garmin, Apple Health, Notion, Excel) into a Syntax vault—or exporting vault data to CSV, JSON, or backups—load the companion skill at `https://syntax.fitness/skill/import-export/SKILL.md`.

