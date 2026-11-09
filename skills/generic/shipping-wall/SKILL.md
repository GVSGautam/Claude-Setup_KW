---
name: shipping-wall
description: "Use when refreshing the monthly shipping wall. Rebuild CSVs."
version: 1.0.0
author: Gautam Guduri
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [reporting, dashboard, csv, static-site, product, roadmap]
    category: generic
    related_skills: [cohort-snapshot, data-analysis-reporting]
---

# Shipping wall

A monthly printable wall chart of what's shipping: one page, one card per
initiative, grouped by status lane, sorted by ship date. The architecture is
deliberately boring — a handful of CSVs feed a static HTML/JS page with zero
build step and zero backend, refreshed by hand (or by an agent) once a month
from whatever planning tool product actually uses.

## Why this shape

- **No backend, no build step.** The dashboard is static HTML + vanilla JS
  that fetches CSVs at page-load and renders cards client-side. Anyone can
  open it with `python3 -m http.server` and a browser — no deploy pipeline,
  no server to keep alive, no framework to upgrade.
- **CSV as the interchange format**, not the planning tool's own export. The
  planning tool (a spreadsheet, a ticket tracker, a roadmap tool) is the
  system of record; the CSVs are a narrow, versioned snapshot of just the
  fields the wall needs. This keeps the dashboard's data contract stable even
  as the upstream tool's schema drifts.
- **Full rewrite every cycle, never a merge.** Each refresh writes the CSVs
  from scratch using only the current cycle's data. Carrying forward old rows
  "just in case" is how a wall meant to show *this month* quietly turns into
  a backlog nobody trusts. If something should persist (e.g. a metric with no
  fresh value this cycle), that's a deliberate carry-forward rule you write
  down, not a side effect of not clearing the file.

## The three-CSV shape (generalise column names to your own tool)

1. **Initiatives** — one row per epic/feature: id, display order, type
   (epic vs. standalone feature), category, title, summary, owner, ship-by
   date, status, confidence, story counts (total/done), a curated highlight
   list, and an optional named metric with from/to values.
2. **Stories** — one row per underlying ticket: which initiative it rolls up
   to, a short description, its lane (e.g. product/design/engineering/live),
   its stage/status, its own ship-by date, owner.
3. **Metrics** — one row per KPI actually being moved this cycle, with a real
   current/from/goal value. Only metrics with an actual number belong here —
   a metric that's just a name with no value renders on the initiative card
   itself, not the KPI strip, and including it here produces a dangling
   "→" with nothing on either side.

Keep the CSVs to exactly the columns the renderer reads by name (a header-row
parse, not positional) — that's what lets you add a column later (e.g. a
per-story owner) without touching the rendering code.

## Monthly refresh workflow

1. **Confirm the scope.** Planning tools that use "one tab/board per month"
   drift in what counts as "this month" — week labels are often release
   batches, not calendar weeks, and items near a month boundary get shuffled
   forward or back by a human. Ask which exact scope is in play; don't infer
   it from a tab name or a date column alone.
2. **Read every row**, with any personal/team filter on the source cleared —
   a filter scoped to one owner or team will silently drop everyone else's
   items if you don't expand it first.
3. **Remap into a canonical bucket list, not the source tool's own grouping
   field.** Free-text "epic" or "parent" fields drift week to week as
   different people type slightly different labels; a stable taxonomy that
   you maintain and intentionally evolve is what keeps the wall's groupings
   comparable month over month. When something doesn't fit an existing
   bucket, make it its own standalone card and flag it for a decision —
   never force-fit it silently.
4. **Rewrite all three CSVs from scratch** per the shape above — this
   cycle's actions only.
5. **Validate before calling it done:**
   - Equal column counts per row, no stray/missing quoting (any free-text
     field with a natural-language comma — a highlight list, a summary —
     must be quoted, or every later column in that row silently shifts).
   - Every value the renderer matches case-sensitively against a fixed
     lookup (status, confidence, lane/stage names) is spelled and cased
     exactly right; anything else silently falls back to a default style
     and is easy to miss on a quick look.
   - Derived counts (e.g. "stories done") agree with what's actually in the
     stories file, not a stale number carried from last cycle.
6. **Sanity-check one structural gotcha that recurs in this shape of tool:**
   a status/lane field and a stage/substage field can disagree about
   something being "live" vs. merely "done" — e.g. a field meaning
   deployment track says "shipped" while the display field used for coloring
   still says the generic "complete" state, so it visually reads as
   "finished but not live." Decide which field wins for display color and
   apply that rule consistently, not per-row.

## Source data: provenance and validation

- Treat the upstream planning tool as the single source of truth and the
  wall's CSVs as a read-only derivative — never hand-edit the CSVs to "fix"
  something that should be corrected upstream, or the two diverge silently.
- If the source renders as a canvas/grid (common in spreadsheet tools), a
  plain text-scrape of the page won't return cell values — pull the
  underlying data export (e.g. a CSV/JSON export endpoint the tool exposes)
  instead of parsing pixels or relying on OCR.
- Only the columns that are actually part of the ticket table matter —
  many planning sheets carry extra scratch areas (release-day checklists,
  priority scratch pads) in adjacent columns that repeat ticket names; a
  naive full-width read will duplicate or misattribute rows from these.
  Scope the read to the real table's column range.
- When the source gives a metric with no value, or a bare one-word label
  that just repeats the initiative title, treat it as noise, not data — skip
  it rather than inventing a number to fill the field.

## Local-serve-and-print workflow

```bash
cd <wall-directory>
python3 -m http.server <port>
```

Open the page in a real, non-sandboxed browser (CSV `fetch()` and CSS get
aggressively cached in sandboxed preview browsers). After **any** edit to a
CSV, the renderer script, or the stylesheet: hard-refresh
(Cmd/Ctrl+Shift+R), not a plain reload — none of these are served with a
cache-busting query string, so a plain reload can silently show stale data
while the file on disk is already correct. This is the single most common
false "my edit didn't work" moment with this shape of dashboard, and it's
also the most dangerous failure mode when only *one* of several related
files gets hard-refreshed — you can end up with a card rendering a mix of
new and old data that looks plausible instead of obviously broken. Verify
counts against the CSV itself when something looks sane but not exactly
right.

To print or share a static snapshot: open in the real browser, print to PDF.
Make sure the stylesheet forces background colors to print
(`print-color-adjust: exact` or equivalent) — otherwise colored status cards
print as plain outlines — and check "background graphics" is ticked in the
print dialog as a fallback.

## Apps Script integration pattern (generalised)

When the source spreadsheet should push a refresh automatically instead of
waiting for a manual pull, an Apps Script bound to the sheet is the natural
fit, with this shape:

- **Trigger**: an edit or a time-driven trigger (e.g. "every Monday 9am," or
  "on form submit") fires the script — not a push from the dashboard side,
  since the dashboard has no backend to receive one.
- **Export step**: the script reads the in-scope tab/range, applies the same
  canonical remapping rules used in the manual workflow (don't let the
  automated path use a different, undocumented mapping than the manual one),
  and writes out CSV-shaped rows.
- **Delivery**: either (a) write the CSVs to a location the static site
  already fetches from (a shared drive folder, a lightweight storage bucket
  with public-read on just those files), or (b) have the script call a
  small endpoint/webhook that commits the refreshed CSVs to wherever the
  static site is actually served from. Keep secrets (API keys, write tokens)
  in the script's own project properties, never embedded in the sheet or the
  static site's client-side JS.
- **Validation parity**: run the same checks the manual refresh runs (column
  count parity, exact-match enum values, quoting on free-text fields) inside
  the script before it writes anything — an automated path that skips
  validation will corrupt the wall silently and nobody will be reading diffs
  to catch it.
- **Idempotency**: since every refresh is a full rewrite, make sure repeated
  automatic runs (e.g. the trigger fires twice) just rewrite the same
  correct output rather than appending or duplicating rows.

## Common pitfalls

- Treating the source tool's own ad hoc grouping/label field as stable
  taxonomy — it isn't; re-derive the canonical mapping each cycle and expect
  it to need small corrections as themes evolve.
- Carrying forward stale rows "to be safe" instead of doing a full rewrite —
  defeats the purpose of a wall that's supposed to show the current cycle.
  Only carry something forward only via an explicit documented rule (e.g.
  a named metric with no fresh value this cycle).
- Un-quoted free-text fields containing commas, which silently shift every
  later CSV column and corrupt just that one card's rendering — far harder
  to spot than a hard parse failure.
- Forgetting the hard refresh after an edit, especially when only one of
  several related files was changed — produces a plausible-looking but
  wrong hybrid card instead of an obvious break.
- Letting an automated (Apps Script or similar) refresh path skip the
  validation the manual path runs — the two paths must apply identical
  rules or they'll eventually disagree about what "the wall" currently says.
