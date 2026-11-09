---
name: cohort-snapshot
description: "Use when comparing calling/outreach arms by stage. Build Excel."
version: 1.0.0
author: Gautam Guduri
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [analysis, excel, sql, cohort, data-quality, reporting]
    category: productivity
    related_skills: [data-analysis-reporting, xlsx]
---

# Cohort snapshot

Builds an Excel workbook comparing multiple outreach arms (e.g. a human-staffed
channel, an AI/automated channel, and a never-contacted control/holdout) on
volume, connectivity and conversion, sliced by a lookup-defined "stage", this
period vs the equivalent prior period.

## Shape of the pipeline

1. **Stage map (CSV) is the single source of truth.** A lookup table translates
   raw, ever-drifting status/event codes from the source system(s) into a
   stable, human-readable "stage" used throughout the report (e.g. one row per
   bank × funnel-step). SQL is *generated* from this CSV — never hand-edit
   generated SQL; edit the map and regenerate.
   - Columns typically needed per row: an ordering key, the display stage
     label, the raw code(s) identifying that stage on each arm's side, which
     source table/dataset an arm's data comes from, any partner/sub-segment
     filter, and which arm the control/holdout rows come from for that stage.
   - Document known mapping traps directly in the CSV's notes column (e.g.
     "raw code X on the control side is actually mislabeled — key off field Y
     instead of the obvious one"). These traps get silently re-introduced
     whenever someone "cleans up" the mapping without reading the notes.
   - Before trusting a refresh, re-run an inventory query listing every
     distinct raw code seen in the current period on every arm's source, and
     diff it against the stage map. Anything missing from the map is silently
     dropped from the report — this is the #1 failure mode.

2. **Emit SQL from the map**, run it against the warehouse, save results as a
   compact intermediate (e.g. headerless pipe-delimited rows in a fixed column
   order) rather than raw query-engine JSON — far smaller and easier to hand
   between steps.

3. **Data-health / outage guard pass.** Don't use a flat "zero activity" test
   for excluding bad data — trickle-in rows defeat it. Instead, for each
   (channel, day), compute that channel's own connect/activity rate against
   its own rolling or period median:
   - well below median (e.g. <15%, with a minimum volume floor so sparse days
     aren't misjudged) → **outage**: exclude that (channel, day) from every
     downstream connectivity/conversion figure.
   - moderately below median (e.g. <60%) → **degraded**: flag on a Data
     Quality sheet, but keep it in the figures.
   Make both thresholds and the minimum-volume floor named constants, not
   magic numbers buried in a query.

4. **Build the workbook** from the two intermediates (main metrics + health).
   Needs `openpyxl`; use a project-local venv, never system Python.

## Output table schema (generic)

- **Volume sheet** — per stage: current-period and prior-period volume by arm,
  plus the automated-channel's share of contacted volume and its period-over-
  period change in percentage points.
- **Connectivity MoM** — per stage, per contactable arm: prior-period %,
  current-period %, and the delta in percentage points. Never put the
  control/holdout on a connectivity sheet — nothing was contacted, so the
  ratio is undefined.
- **Connectivity head-to-head** — per stage: contacted / reached / rate for
  each contactable arm side by side, plus the gap between arms in pp.
- **Conversion MoM** — per stage, per arm including control: prior vs current
  conversion %, delta in pp. Conversion windows on both periods should be cut
  off the same number of days before "now" so an immature period isn't
  penalised relative to a mature one.
- **Conversion head-to-head + lift** — per stage: base, conversions, rate per
  arm, plus **lift vs control** (arm conversion % ÷ control conversion %) for
  each contactable arm. Lift is the only genuinely incremental measure — a raw
  conversion rate rewards an arm for contacting people who would have
  converted anyway.
- **Data Quality sheet** — every outage/degraded (channel, day), the arm's
  period median used as baseline, and known instrumentation gaps (stages
  where one arm's data exists operationally but isn't wired into the
  reporting source — never read "em dash" as "arm did nothing").
- **Notes/Method sheet** — definitions, window choices, arm/source mapping,
  and what's deliberately out of scope.

## Cell highlighting convention

Colour only the current-period cells on the MoM sheets, and write a legend row
under each table (skip the legend row when scanning for the last data row so
re-runs don't drift it or double-count).

- **Red = a level problem** (an absolute floor is breached): connectivity below
  a per-arm floor, or conversion below the control/holdout.
- **Amber = a trend problem** (period-over-period move exceeds a threshold):
  a connectivity drop of N+ percentage points, or conversion falling below some
  fraction of the prior period.
- A cell failing both is shown red — the level problem is the more serious
  verdict.
- Use **relative** thresholds for conversion drops (e.g. "below 80% of last
  period"), not flat percentage points — a 2pp fall means very different
  things at 7% conversion vs 36%. Percentage-point thresholds are fine for
  connectivity because it typically sits in one narrow band (e.g. 45–95%).
- Keep thresholds as named constants at the top of the build script, not
  inline magic numbers, so they can be tuned without touching logic.
- The highlighting function should be safely re-runnable standalone on an
  already-built workbook (load without `data_only`, re-apply, re-save) so a
  file with hand-edits on other sheets can be re-marked without regenerating
  everything.

## Definitions worth stating explicitly

- **Connectivity %** = reached ÷ contacted, person/lead-level, not event-level.
- **Conversion %** = goal event within N days of entry ÷ eligible base. Any
  rows that converted *before* being contacted should be excluded from both
  numerator and denominator (they can't be attributed to the outreach).
- **Conversion cutoff** — both periods' conversion windows stop N days before
  the period end, so the current (less mature) period isn't penalised for
  leads too young to have converted yet.
- **Lift vs control** = arm conversion % ÷ control conversion %.

## snapshot.py — parameterise everything company-specific

The build script should take as parameters (CLI flags, config file, or env
vars — not hardcoded constants):
- source table/dataset names per arm,
- the stage-map CSV path,
- the as-of date and period length,
- output path,
- the outage/degraded thresholds and connectivity floors.

Company-specific column names, catalog/schema names, table names, partner
names and thresholds belong in the stage-map CSV and a config block — never
inline in the SQL-generation or workbook-building logic. This is what makes
the same script reusable across companies/datasets: swap the config and the
stage map, the logic underneath doesn't change.

## Common pitfalls

- Treating an "em dash" / missing cell as a true zero — it usually means an
  arm has no leg at that stage, or that leg exists operationally but isn't
  wired into the reporting source yet. State this explicitly on the Data
  Quality sheet.
- Re-unioning a legacy/overlapping source table with its replacement — check
  for near-total overlap first, or you will double-count.
- A rarely-active arm (e.g. one that ran one day this period) will trip an
  absolute floor and look like a failure when it's actually just dormant —
  worth a verbal caveat alongside the number, not a silent flag.
