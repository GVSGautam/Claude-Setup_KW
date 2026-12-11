# Workbook layout conventions

A spreadsheet deliverable is judged on whether it looks like the reader's own work. These are the
conventions that made that true in practice; the specific theme indices are less important than
having *one* set and applying it without variation.

## Conventions

Measured off the reader's own hand-edits. Match them exactly — the point is
that the workbook looks like they built it, not like a tool emitted it.

- Calibri throughout. Body 11, section headings 12 bold.
- **No gridlines.** Column A is a 3-wide spacer; content starts at B2.
- **Framing line at B2:** size 12, bold, italic, theme-5 font. The question this sheet answers.
- **Section bands:** size 12 bold on a theme-8 fill. Width varies by sheet — B:C where a narrow
  band suits, B:H on dense sheets. Follow whatever that sheet already does.
- **Intent line** directly under each band: size 12, plain. What this step is doing.
- **Table headers:** size 11 bold, theme-0 (white) font on theme-3 fill, centred, thin border.
- **Input cells:** bold on theme-9 (orange) fill. Only hardcoded inputs get this.
- **Small print:** size 10 or 11 italic, grey `7F7F7F`.
- **Notes column** on the right, anchored to the row of the section it describes — not one
  continuous block. First block headed **"Notes"** (bold); later blocks **"Additional Notes"** and
  **"Queries:"** (bold italic).
- Sheet ends with: numbered **Insights** → a highlighted conclusion block → **Next / Queries**.
- Labels are short noun phrases, not sentences. Detail lives in the notes column.

## Why this is a reference and not a preference

Layout drift is the tell that a workbook was assembled rather than authored. A reader who edits
your sheet and finds their own conventions preserved in the next one trusts the next one more.
Pick the conventions off *their* file, write them down, and stop re-deciding each sheet.

## The one that will bite you

Excel charts do not survive an `openpyxl` round-trip. A chart styled in Excel has three parts —
`chart1.xml`, `style1.xml`, `colors1.xml`. `openpyxl` rewrites the first at lower fidelity and
drops the other two entirely, silently, on save.

Every programmatic write must therefore be two steps: build into a temp file, then splice
`xl/charts/*` and `xl/drawings/*` back verbatim from a copy of the pre-edit file, re-adding the
dropped `style*`/`colors*` parts and merging their `[Content_Types].xml` overrides. Drop any
override whose part does not exist or Excel reports the file as corrupt.

Also: inserting or removing columns breaks chart series references, and those live inside
`chartN.xml` as ranges the library does not update. Check for the `~$name.xlsx` lock before
writing — writing to a file open in Excel means the next manual save wipes your changes. Reset
`dc:creator`, which defaults to the library name, or the deliverable credits a Python package as
its author.
