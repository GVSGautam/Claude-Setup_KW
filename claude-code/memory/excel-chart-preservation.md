---
name: excel-chart-preservation
description: "Editing Gautam's .xlsx with openpyxl destroys his hand-built charts — splice the chart XML back every time"
metadata:
  node_type: memory
  type: feedback
  modified: 2026-10-23T07:23:27.108Z
---

When editing one of Gautam's workbooks programmatically, **openpyxl silently degrades hand-built charts** on save: it re-serialises them at lower fidelity and drops `xl/charts/styleN.xml` and `colorsN.xml` entirely. Every write must be two steps:

1. Build with openpyxl into a temp file.
2. Splice `xl/charts/*` and `xl/drawings/*` back verbatim from a copy of the pre-edit file, re-add the dropped `style*`/`colors*` parts, and merge their `[Content_Types].xml` Overrides — dropping any Override whose part doesn't exist, or Excel reports the file as corrupt.

Also:
- Inserting/removing columns breaks **chart series references** — patch the ranges inside `chartN.xml` by hand (they are not formulas openpyxl updates).
- Copy the live file to a backup **immediately before each build** and point the splice at *that* backup. Using a stale backup once overwrote his live file with an older state.
- Check for the `~$<name>.xlsx` lock before writing; writing to a file open in Excel means his next save wipes the changes.
- Verify with `soffice --headless --convert-to xlsx`, then scan for `#` errors (must be 0) and confirm the chart count is unchanged.
- `dc:creator` defaults to `openpyxl` — reset it to his name, or the deliverable names a Python library as its author.

**Why:** he builds charts by hand in Excel and edits sheets between turns; a silent downgrade or a lost chart is invisible until he opens the file.
**How to apply:** treat the splice as mandatory, not an optimisation, on every single write. See [[excel-deliverable-style]].
