# House style

Reverse-engineered from the resumes {{YOUR_NAME}} supplied as references: his own CV (management /
generalist) and three strong SDE resumes (a candidate — {{SCHOOL}}/{{COMPANY}}, another
candidate — {{COMPANY}}, a third candidate — {{COMPANY}}).

## The grid

The distinguishing feature of the house style is a **left label column** running down the
experience section:

```
 Product Management   • Spearheaded 0-1 launch of a new product line, unlocking a {{METRIC}} monthly run-rate
                      • Scaled a post-transaction feature {{METRIC}}x with funnel fixes and iOS rollout
 Leadership           • Built investor reporting supporting fundraise readiness
```

The label carries the *why / domain*; the bullet carries *impact then mechanism*. This is how
the golden circle survives inside a one-line bullet.

For consulting or project-shaped work, a full-width italic context line replaces the label:

```
 GTM Strategy (Electronics)
 > Project Overview: market expansion for a consumer durables manufacturer, sizing a
   multi-million-dollar opportunity across offline and online channels
   • Boosted margins by a double-digit percentage by shifting e-com to a direct marketplace model with led spend planning
```

## Header

```
NAME
Role descriptor | second descriptor
City, Country | phone | email | linkedin
```

{{YOUR_NAME}}'s own CV also runs a credential strip — `{{COMPANY_A}} | {{COMPANY_B}} | {{COMPANY_C}} | {{SCHOOL_A}} | {{SCHOOL_B}}`.
Use it when the brand names are the strongest asset on the page; skip it when they are not.

## Org and role lines

```
### Company X | City, Country
#### Role Title | Jul 2023 - Present | 22 months
```

Org bold left, location right. Role italic left, dates and **tenure in months** right. Months
are stated explicitly — it is a house convention, not decoration.

## Section order by role class

**Software / data / ML engineer** (matches all three SDE samples; two of the three candidates lead
with skills):

1. Header (no prose summary — none of the three has one)
2. Technical skills, grouped by kind: Languages / Backend / Cloud / Data / Tooling
3. Professional experience (newest first, sub-section labels)
4. Projects — only when they show something the job history cannot
5. Education — one line unless the institution is the selling point
6. Achievements and certifications

For someone 2-4 years in, experience outranks projects; move Projects below Education, or cut
it, once the job history carries the resume.

**Business / management / strategy** (matches {{YOUR_NAME}}'s CV):

1. Header with credential strip
2. Two-to-three line summary — years, domains, and the three biggest outcomes
3. Professional experience with sub-section labels and project-overview lines
4. Scholastic achievements and skills (patents, case wins, certifications) with a right-hand year column
5. Extra-curriculars and positions of responsibility, with scope numbers (team size, budget, footfall)

The bottom two sections are where career *spikes* live — the non-obvious, memorable items.
Keep them; they are disproportionately what gets asked about in interviews.

## Justification

{{YOUR_NAME}}'s CV justifies its bullets, and lines run to the right edge so each experience block
reads as a solid rectangle. The renderer reproduces this:

- `text-align: justify` on every bullet and paragraph.
- A one-line bullet is stretched flush to the right edge only when it already fills 90%+ of
  the column; below that it stays ragged and `lint.py` reports how many characters of room
  are left.
- The consequence for writing: aim each work-experience bullet at the top of its range. A
  bullet that stops at 70% of the line is not "concise", it is under-specified — it is missing
  a scope number, the tool, or the consequence.

## Measured line budget

At the renderer defaults (Letter, 0.45in margins, 10pt Helvetica Neue, 1.35in label column),
the longest work-experience bullet that stays on one line is **about 92 characters**. Treat
~90 as the working ceiling and let `lint.py` confirm it. With no label column the budget rises
to roughly 118 characters.

## Numbers

Use the number that conveys **scope** when impact is unmeasurable: {{METRIC}} pincodes, {{METRIC}}
monthly leads, {{METRIC}}+ employees, {{METRIC}}+ services. Scope numbers are as credible as impact numbers
and are usually easier to source honestly.

Dates and tenure do not count against the two-number limit; `lint.py` already strips them.
