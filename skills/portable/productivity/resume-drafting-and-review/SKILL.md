---
name: resume-drafting-and-review
description: "Use for resume drafting. Golden circle + frontload."
version: 2.0.0
metadata:
  hermes:
    tags: [resumes, career, drafting, review, one-pager, job-applications]
---

# Resume Drafting and Review

Draft, review and rewrite resumes to {{YOUR_NAME}}'s house principles, then prove the result
mechanically by rendering it and linting the rendered PDF.

Scripts live beside this file:
- `scripts/render.py` — Resume-Markdown source to a 1-page PDF (format spec in its docstring).
- `scripts/to_docx.py` — the same source to an **editable one-page Word .docx**. This is the
  default deliverable: {{YOUR_NAME}} wants Word out, so the person can keep editing it.
  `--verify` converts the .docx back to PDF through LibreOffice and lints the real Word
  geometry — always use it, because Word's layout is not Chrome's.
- `scripts/lint.py` — measures the rendered PDF: page count, bullets that wrap, numbers per
  bullet, lines that fall short of the right edge.

All three share one parser (`render.parse`), so the PDF and Word paths cannot drift.

See `references/house-style.md` for the layout, section order per role class, and the
measured line budget.

## Default mode: suggest, do not modify

**Never edit the resume file unless explicitly asked to.** The default output of any session
is a set of *proposed* changes, at two levels, for the person to accept or reject:

1. **Segment level** — what should move, merge, be cut, or be regrouped, and why.
2. **Sentence level** — the specific rewrite for each bullet, shown as current vs proposed
   with the issue named.

Write to the master source or produce a new document only on an explicit instruction
("apply these", "update the file", "give me the new version"). Rendering a draft for review
is fine when asked for a document; silently rewriting the source is not.

When a batch of suggestions is accepted, apply exactly those and say what was applied.

## Always do this first

**Ask what roles this resume is for before touching a single bullet.** Title, seniority,
company type, and any real JD. A resume is written against a target, not in the abstract.
If the answer is "a few different things", build one master and name the variants.

Then inventory the raw material — current resume, the person's own account of the work.
**Never invent a metric.** If a bullet needs a number, ask for it: how many users, what was
the before/after, how often did it run, how big was the dataset. An unanswered number is
better left out than guessed.

## Hard gates (non-negotiable)

1. **One page.** No exceptions. If it does not fit, cut content — do not shrink the type
   below 9pt to fake it.
2. **Work-experience bullets are one rendered line.** Not "roughly one line" — one line in
   the PDF. A second line is allowed only when the point is genuinely load-bearing for the
   target role, and then it is a deliberate exception you call out.
3. **At most 2 numbers per bullet.** Three or more reads as noise and nobody parses it.
   Not every bullet needs a number; aim for a number on most, not all.
4. No invented metrics, titles, tools or dates.

## Typography: justified, and lines that reach the right edge

From {{YOUR_NAME}}'s own CV. The experience block should read as a **justified rectangle**, not a
ragged list.

- Every bullet and paragraph is `text-align: justify`.
- A one-line bullet that naturally fills **90%+ of its column** is stretched flush to the
  right edge (`render.py --fill-threshold`, default 0.90). That is the "adjust the spacing
  within a threshold" rule, applied automatically.
- A bullet below that threshold is left ragged on purpose and **flagged by `lint.py` as a
  SHORT LINE with the number of characters of room left**. The fix is editorial, not
  typographic: add the scope number, the tool name, or the consequence that is missing. Never
  pad with filler to reach the edge.
- So the target for every work-experience bullet is a narrow band: **long enough to fill the
  line, short enough not to wrap**. At the renderer defaults that is roughly 88-95 characters,
  but character count is only a proxy — the lint measures the actual rendered width and is
  the authority.

## Guiding principles (judgement, not rules)

### Golden circle vs frontloading — they collide, and frontloading usually wins

Sinek's why to how to what is the aspiration; frontloading (most important thing first, at
the top of the section and at the left of the line) is the constraint that a recruiter's
six-second scan actually imposes. When they fight, frontload.

**The house trick that dissolves the conflict:** lift the *why* out of the bullet and put it
in the structure above it, so the bullet itself can open with impact.

- A **sub-section label** in the left column carries the why for a group of bullets
  (`@ Pipelines`, `@ Investor Relations`, `@ Pricing Operations`).
- A **one-line context note** (`> Project Overview: ...`) carries the why for a consulting or
  project-shaped engagement, then every bullet under it is pure impact-then-mechanism.

With the why hoisted, the bullet becomes: **outcome first, mechanism after** — joined by
*by / with / through / via*.

> Enabled {{METRIC}} YoY GMV growth across {{METRIC}} pincodes with {{METRIC}} accurate pricing and offers

Not: "Worked on pricing accuracy, which enabled...".

### Frontloading is not vagueness

"Drove transformational impact" frontloaded is still empty. The front of the line needs a
concrete outcome; the back needs enough mechanism to be credible.

### Topload the page too

Same rule one level up: the section a recruiter reads first should be the one that wins this
role. Most recent and most relevant role first, strongest sub-section first within a role,
strongest bullet first within a sub-section.

### Break work experience into sub-sections

A flat list of six bullets under a job title is unreadable. Group them under 1-3 word theme
labels in the left column. This is the highest-leverage move in the whole format: it gives
free context, proves breadth, and lets each bullet skip its own setup.

## Role shapes

The shape changes with the target. See `references/house-style.md` for full section orders.

| Target | Lead with | Distinctive sections |
|---|---|---|
| Software / Data / ML engineer | Technical skills block, then experience | Skills grouped by kind; Projects section; education short |
| Business / management / strategy | Summary, then experience with sub-section labels | Career spikes and trajectory; education and scholastic achievements carry weight; extra-curriculars with leadership scope |
| Hybrid (founder's office, product) | Experience | Both: a compact skills line and a spikes section |

Treat these as starting shapes, not straitjackets, and say why when you deviate.

## Workflow

1. **Target** — ask for roles/JDs. Nothing starts before this.
2. **Inventory** — read the current resume; list every claim with its evidence and its gaps.
3. **Shape** — pick the role shape and section order; say what gets cut and why.
4. **Draft** — propose the changes (segment level, then sentence level). Only write the
   Resume-Markdown source when the changes are accepted or a document is explicitly asked
   for. Format spec is in `scripts/render.py`'s docstring.
5. **Render** — `python3 scripts/render.py src.md -o out.pdf` for PDF, or
   `python3 scripts/to_docx.py src.md -o out.docx` for an editable Word file (default
   deliverable). Add `--autofit` to let the PDF path shrink type to reach one page.
6. **Lint** — `python3 scripts/lint.py out.pdf --source src.md`. Fix every FAIL. Decide,
   bullet by bullet, on each WARN — do not blanket-silence them.
7. **Review with the person** — bullets must be accurate and sound like them. On someone
   else's resume, they get the final say on every claim.
## Every session: review section by section, then line by line

This is the default opening move for any resume session, new draft or edit. Do **not** jump
straight to rewriting individual bullets.

### Pass 1 — segment level (the whole section at once)

For each section, before touching any single line, answer:

- **Does this section earn its space** against the target role, or should it be cut or merged?
- **Is it in the right position** on the page — does the top third hold the three things that
  win this role?
- **Are the sub-sections the right cut of the work?** Group labels should map to what the JD
  asks for, not to how the work happened to be organised internally.
- **Is the sequence right** inside it — strongest group first, strongest bullet first?
- **What is the collective story?** Read the bullets as a block: do they repeat a verb or a
  claim, do they all sit at the same altitude (all tactical, or all vague), and is there a
  visible progression across roles?
- **What is missing** that the JD wants and this section could honestly carry?

Propose the segment-level moves first and get a decision on them. Restructuring makes some
line edits irrelevant, so doing lines first wastes both sides' time.

### Pass 2 — line level

Only then, bullet by bullet, present:

| # | Current | Issue | Proposed |
|---|---|---|---|

Where *Issue* names the specific failure — buried outcome, no number, wrong number (activity
not impact), repeated verb, vague mechanism, wraps, short line with N characters of room,
wrong sub-section. Give the proposed replacement in full, not a direction to go in.

Flag the trade-off out loud when a principle is deliberately broken, and say which principle
and why.

### Pass 3 — render and lint

Render, lint, and report the mechanical result with the draft. Never hand over a resume
without having run `lint.py` on the actual PDF.

## Review checklist (when reviewing rather than drafting)

Go line by line and say, for each bullet, which of these it fails:

- Does the first five words carry the outcome, or setup?
- Is there a number, and is it the *right* number (scope or impact, not activity)?
- Does it survive the "so what" test — would a hiring manager care?
- Is the mechanism specific enough to be credible, and does it name tools the JD wants?
- Does it duplicate a verb or claim already used elsewhere? (Repetition across bullets is the
   most common flaw in a reviewed resume.)
- Is it in the right sub-section, and is the sub-section in the right place?

Then step back: does the top third of the page contain the three things that win this role?

## Pitfalls

**Don't let `--autofit` paper over bloat.** If it had to drop to 8.5pt, the content is too
long. Cut, then re-render at 10pt.

**The lint measures, it does not judge.** A wrapped bullet in the skills block is fine; a
wrapped bullet in work experience is a rewrite. `lint.py --source` scopes this automatically,
so always pass `--source`.

**Tenure in months is a deliberate house choice.** `15 months (Jul'24 - Oct'25)` pre-empts
the "how long were you actually there" question instead of leaving the reader to subtract.
It also exposes short stints — if a stint is short, decide consciously whether to show it.

**A sub-section label is not a job title.** Labels are themes (`Pipelines`, `Leadership`),
and must read as clearly subordinate to the role line above them.

**Word is not Chrome.** A .docx built to the same page geometry still lays out differently.
Always run `to_docx.py --verify`; never infer the Word result from the PDF lint. Two Word
specifics: column widths need a fixed `tblLayout` plus `tblGrid` entries (setting `cell.width`
alone silently leaves the text column too narrow, which wraps most bullets), and the flush
right edge comes from Word's `DISTRIBUTE` alignment, which must never be applied to a bullet
that wraps — it would stretch the short final line apart.

**Do not trust a vision model to judge the layout.** It has reported ragged margins and
misaligned columns on output that measured flush to within 0.5pt. Verify geometry by reading
word coordinates out of the PDF, not by looking at a screenshot.

**`.pages` files cannot be read.** Pages stores IWA binary; ask for a PDF or .docx export.
PDF and .docx both read fine with `read_file`.

**Character count is not line width.** A 91-character bullet can wrap while a 92-character one
fits, because glyph widths differ. Never approve a bullet on its character count — render and
lint it.

**The first bullet of a labelled group shares its PDF line with the label.** `lint.py` handles
this by finding the bullet glyph anywhere in the line; if you ever rewrite the extractor,
keep that behaviour or it will silently miss one bullet per group — and those are exactly the
bullets most likely to be over-long.
