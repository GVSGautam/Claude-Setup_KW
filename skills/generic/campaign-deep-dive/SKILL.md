---
name: campaign-deep-dive
description: "Use when deep-diving a calling/outreach campaign vs control."
version: 1.0.0
author: Gautam
license: MIT
metadata:
  hermes:
    tags: [analysis, telecalling, conversion, ab-test, sql, excel]
    category: productivity
    related_skills: [data-analysis-reporting, xlsx, cohort-snapshot]
---

# Campaign deep-dive

One-off analysis of a **specific** calling/outreach campaign against a control (never-
contacted) group: is it beating control, where is the funnel dropping, what are customers
saying, and which stated reasons convert.

Not the recurring periodic snapshot comparing multiple arms (human / automated / control)
by stage — that is a separate, simpler recurring report (see `cohort-snapshot`). Use that
one for "how is outreach doing this period". Use this one for "we launched campaign X, dig
into it".

## When to use

- A new or recently-launched calling/outreach campaign needs a one-off deep dive.
- Someone asks "is this campaign actually working / where are users dropping".
- A circulated campaign workbook needs auditing, or two versions of it disagree.
- Reason-level or agent-notes conversion has to be tied back to a control benchmark.

Do **not** use for a recurring periodic refresh of a standing multi-arm report — that is
the simpler, repeatable job.

## Answer in this order, always

The order is the deliverable. Do not lead with the test-vs-control result.

1. **The funnel** — absolute users at every step, unconditional and step-to-step. No control
   yet.
2. **Calling/contact activity** — dials/sends, connected / failed / busy / no-status,
   attempts, outcomes.
3. **Is it beating control** — only now, and only after the audit in the next section.
4. **Where is the drop** — ranked by users lost, not by percentage.
5. **What customers say** — dispositions and note themes.
6. **Which reasons convert** — reason-level conversion vs control, for script/targeting
   changes.
7. **Extra / method** — confounds, what cannot be measured, every decision and its effect.

Sheet 1 must tie **exactly** to whatever funnel view the team already circulates, raw flags
and all. If you re-cut the base, do it on the test-vs-control sheet only and show the
reconciliation. A deck whose top-line funnel disagrees with the team's existing number gets
argued with instead of read.

## Audit before you compare (this is where the answer is decided)

Run all five. Each one has flipped a published result in practice.

### 1. Observation window per step

```sql
SELECT {{assignment_date}}, count(*) n,
       sum(step1) s1, max(step1_ts) mx1,
       sum(step2) s2, max(step2_ts) mx2
FROM {{contact_table}} GROUP BY 1 ORDER BY 1
```

If one step's `max(ts)` stops earlier than another's, the steps are measured over different
windows and **every downstream drop is exaggerated**. Cap leads so
`assignment_ts + horizon <= min(all step ceilings)`.

Also check whether outcomes come from a **single source or multiple sources**: if step 1
and step 2 live in different tables (one frozen, one live), the steps have invisibly
different observation windows even if you write them the same. Example: one outcome field
came from a frozen snapshot with an early ceiling while a downstream outcome came from a
live event stream with a much later ceiling. The step-to-step conversion read far lower on
the snapshot than on live data purely from truncation. Freeze the cohort assignment,
re-derive **all** outcomes from the same live sources, and reconcile every number against
the corrected version.

### 2. Differential truncation between arms

The big one. A snapshot that ends on a fixed calendar date cuts more from the arm that
converts **slower**. Contacted leads often convert within hours; control converts slowly and
organically — so a shared cut-off removes more control conversions and **manufactures a
positive lift**.

Test for it by building a sensitivity table (`scripts/sensitivity.py`). If the only
significant specification is the one with unequal windows, it is an artefact.

### 3. Cohort purity

```sql
SELECT {{source_field}}, {{cohort_field}}, count(*) FROM {{contact_table}} GROUP BY 1,2 ORDER BY 1,2
```

Any source sitting entirely in one arm contaminates the benchmark. A classic case: one
acquisition source lands 100% in control and converts multiples higher than the rest of
control, so leaving it in **understates** the campaign. Remove it, quantify what removing it
did, and flag the cause as unconfirmed until corroborated.

### 4. Pre-contact conversions

A flag like "converted before first contact". A customer who converted before the first
dial/send cannot have been converted by it. Exclude from numerator **and** denominator.

### 5. Partial days and broken days

```sql
SELECT {{assignment_date}}, round(100.0*sum(attempted)/count(*),1) att_pct,
       sum(connected) conn, count(*) n FROM {{contact_table}} GROUP BY 1 ORDER BY 1
```

Launch day is usually partial (e.g. a fraction of the normal attempt rate). A partial day
dilutes test toward control. Drop it, and never let it carry a clean-window test on its own.

Also watch for **broken days**: a calendar date where one arm has dials/sends but zero
connects/opens, signalling a routing error, vendor outage, or data gap. A one-day anomaly
that swallows the whole story means the story does not exist; flag it and rerun without it.
Document which direction removing it moved the answer.

## Splits that are usually missing and usually decisive

- **Channel/platform (e.g. app vs web, or voice vs SMS)** — check it first, every time. A
  channel that structurally cannot reach a downstream step (e.g. a web flow that requires an
  app install before a later step) will show "0%" on that step — that is not a behaviour
  finding, it is a measurement wall. Do not rank one channel against another on a step the
  measurement cannot see; instead check whether a prerequisite (install, signup, etc.)
  differed, using a corroborating signal (device/OS fields in the event stream) rather than
  the step itself.
- **A multi-step channel journey needs its prerequisite step flagged.** If users must
  complete an intermediate action (install an app, verify an account) before a later step,
  label the step that spans it as a **combined** step (e.g. "step N → step N+2, includes
  install"), not a plain funnel link.
- **Contact status**, not just connected: `completed` / `failed` / `busy` / NULL. A large
  NULL share means every connect rate carries that much uncertainty.
- **Attempt number** — connect rate normally peaks at attempt 2 and decays; it tells you
  where to cap re-contacts.
- **Partner / acquisition-source cohort** — the funnel's coarse `source` column often hides
  individual partners under one umbrella bucket. The real tag usually lives in event
  properties on an app-install or registration event and is only joinable for users who
  installed/registered.

## Never do these

- **Never compare cohorts within the treatment arm and call it performance.** "Talk time
  >60s converts 4x" is selection: engaged customers both stay on the call and convert. The
  tell is that leads in test which were *never attempted* convert **below** control — not
  contacting them cannot have harmed them, so the list is ordered by something
  quality-correlated. Only test-vs-control is clean. Do not let anyone price a vendor
  contract on this.
- **Never report a tag whose only occurrence is post-progress as a reason.** A keyword that
  can only be mentioned after the customer has already passed that step, or been rejected by
  policy, is **outcome-adjacent**, not a reason. Grey it out and note that it measures
  progress, not persuasion. See `references/reason-tagging.md` for the full list and the
  test for outcome-adjacency. Example pattern: a "document unavailable" tag that scored far
  above control turned out, on reading the raw notes, to fire on users who had already
  passed the step and hit a *later* blocker — the tag measures a downstream friction event,
  not a pre-conversion objection. Left visible with the contamination flagged, not deleted.
- **Never use a benchmark from a different datamart/dataset without flagging the
  separation.** When building a positive-control comparison (a known genuinely real-time
  campaign) and the positive control lives in a different dataset than the test arms (e.g.
  a human-run channel's dataset vs an automated channel's dataset), note this loudly in the
  workbook. The datasets may have different write cadences, and a batch signature in one
  does not prove batch (or real-time) in the other. Use the positive control as a **prior**
  on what real-time looks like, pair it with an independent check on the contact-event side,
  and state the data lineage plainly.
- **Never measure latency from a batch write-timestamp.** A "record creation timestamp" is
  usually a write time (when the row was inserted), not an event time (when the customer
  acted). It measures list-handover-to-dial batch timing, not drop-off-to-dial latency. Use
  it only to detect whether leads are batch-processed; if you need true latency, find the
  event-time column (it will have high-cardinality minute-level distinctness). For real-time
  signatures, pair the write-timestamp check with contact timestamps from the dial/send
  table — if both show batch, the feature is batch or absent.
- **Never write to a workbook that is open in the spreadsheet app.** The write is lost when
  the user saves over it. Ask them to close it, then overwrite the existing file in place —
  do not spawn a new version. Standing preference: fewer files to track beats a version
  trail. Reuse the existing filename and formatting on every new campaign rather than
  creating a new workbook.
- **Never take a derived column on trust when the headline rests on it.** A field like
  "channel" (app vs web) can decide the whole finding, so validate it against a second
  system before reporting: one value's rows should carry a corroborating signal (e.g.
  mobile-OS event properties), the other value's rows should be largely absent from it.
  State plainly whatever you could not corroborate.
- **Do not report conversion for steps where step attribution is circular by definition.**
  If users are attributed to "called between step A and step B" using the step-B timestamp
  itself, then by construction almost nobody in that bucket has reached step B. Conversion
  becomes "of those who did not reach step B, X% reached step B" — unfalsifiable. Show
  distribution only; explain why conversion is not reported.

## Separate persuasion from policy

Before blaming the script, check the structured eligibility/policy flags. A caller cannot
talk a customer past a credit/eligibility policy or a service-area restriction. Corroborate
independently in the event stream by timestamp-matching converters against the
rejection/decision event — if the decision fires seconds after submission, it is automated,
not a human judgment call.

Also watch the denominator: "95% rejected" computed on the few who reached the policy check
is **not** "95% of everyone contacted cannot be approved". Say which one you mean.

### The branch split: eligible vs rejected

When the policy runs, split the funnel into three branches:

1. **Eligible** (policy_run = 1, rejected = 0)
2. **Rejected** (policy_run = 1, rejected = 1)
3. **No policy run** (policy_run = 0) — flag inconsistency

The first two are the meaningful split. Do this on the step **after** the eligibility check
fires. Report:
- **Absolute users in each branch at each downstream step.**
- **Step-to-step conversion within eligible only** — this is the unconfounded funnel.
- **Comparison to control, same split** — e.g. test eligible 60%, control eligible 62%. This
  answers "does the campaign move the gate itself?"

**The headline**: if eligible users convert at a materially high rate, the funnel is not
broken — policy is the gate, not behaviour. A low overall conversion rate can become a much
higher-looking story once you remove the policy-driven denominator. This is often what
changes the recommendation entirely.

## The workbook is the living record; the script is the canonical generator

Store each campaign's **single living workbook** in one agreed location. Do not version it
or fork it. When updates are needed, regenerate it from the builder script
(`scripts/build_workbook.py` in this skill) and **overwrite it in place** — use the same
filename and formatting.

The script, not the spreadsheet file, is the source of truth. If a sheet's numbers need to
change, update the builder, re-run it, and the file is the new canonical version. This
avoids the classic trap of v2/v3/v4 copies living in email with conflicting contents.

**Standing workbook convention**: overwrite, do not fork. Fewer files to track beats a
version trail. On every new campaign, reuse a consistent naming pattern and match the
existing formatting — it is your template.

## Result visibility and review

Structure the output folder for clarity when users want to trace the answer (it will be
asked). Put workbooks at the top level, code and data in subdirectories. At minimum:

```
<Campaign>_<Date>/
├── <Campaign>_<Month>.xlsx            ← the deliverable
├── README.md                          ← what things are, the traps, open loops
├── code/
│   ├── pull_*.py                      ← warehouse → data/
│   ├── an_*.py                        ← analysis → xlsx sheets
│   ├── build_workbook.py              ← reads data/ → xlsx
│   ├── library.py                     ← shared (SQL, themes, test harness)
│   └── scratch/                       ← schema exploration, throwaway
└── data/                              ← pulled CSVs, regenerable from code/
```

The README must carry: the headline in a table (question → answer), which earlier numbers
were wrong and why (with the reconciliation step number), the observation window, every
audit result that changed the answer, and the open loops that block re-run or updates.

When an error is discovered during or after the first build (e.g., benchmark
misattribution, pooled vs split arms), add a **Corrections** section to the README and a
dedicated sheet in the workbook listing:
- What was wrong.
- Why it matters (does it change the conclusion, or just the attribution/wording).
- What changed.

This prevents the same error recurring in the next re-run and keeps the workbook transparent
to readers who are trying to follow the logic.

## Journal it

Every deep dive is worth a short session note somewhere durable: Goal · Outcome/Decisions ·
Traps paid for this session · Reusable bits · Open loops · Deliverable · Related. Update
whatever "current state" doc the team keeps when a finding changes or overturns one already
listed there.

## Reporting

- Two-proportion z-test, two-tailed, p<0.05. `p=0.09` is not significant and is not a trend.
- Grey / "n<10" any cell under 10 customers.
- State power honestly: "no detectable effect" is the claim when control is small, never
  "proven to do nothing".
- Every methodological decision gets a line saying **which direction it moved the answer**.
  Corrections that cut both ways make a null result credible: e.g. "removing a broken
  single-day routing error moved the result from significantly negative to not significant
  either way — that one-day anomaly swallowed the story."
- Keep reads to one bold claim + one evidence line. No paragraphs.

## Batch signature detection (the core test for claimed real-time)

When a campaign claims to be real-time (e.g., a drop-off event triggers an immediate
contact), **DO NOT** trust the ship date. Check the timestamp distribution. See
`references/batch-vs-realtime.md` for full method, calibration, and pitfalls, but the
one-liner is:

**Real-time**: high distinct-minute count per day, all 24 hours populated.
**Batch**: a handful of distinct minutes per day, typically a few hours total, same times
every day.

If a claimed real-time campaign still shows a batch signature well after launch, it either
shipped but the backend still batch-processes, or it did not ship. Use this to decide
whether to measure for a real-time effect at all — you cannot find what is not there.

**Critical pitfall**: a record's creation/write timestamp is usually a **write time** (when
the row hit the datastore), not an **event time** (when the customer acted). A genuinely
real-time dial could still be batch-logged. Always pair this test with a second check on the
dial/contact side (first-contact timestamps, completion patterns, or agent-stamped event
logs). If both show batch, it shipped batch or not at all. Document whichever you can
verify.

### Explaining the metrics to non-analysts

When presenting batch-signature findings to business stakeholders, use this structure:

1. **State the question first**: "Did this feature actually ship when we said it did?"
2. **Show raw examples**: Pull 20–30 actual timestamps from each cohort, grouped by day.
   - Batch example: all rows on a day land within about a minute of each other.
   - Real-time example: rows scatter throughout the day.
3. **Then name the metric**: "On that day, the batch campaign had N distinct clock-minutes
   total; the real-time one had M."
4. **Translate it**: "If a customer abandons a form at random times (which they do), and the
   system really captures it instantly, the timestamps should scatter across every hour of
   the day. This one clusters at two fixed times — times when a scheduled job runs. No one
   abandons forms in synchronised bursts."
5. **Conclusion**: "Either the feature shipped but the logging is still batched, or it did
   not ship. Either way, the campaign is not actually real-time."

Avoid the term "distinct HH:MM" with non-technical audiences. Show the raw data first; the
metric is just a count of how many different times appear.

See `references/data-requirements.md` for the shape of data this method needs,
`references/reason-tagging.md` for reason-tagging pitfalls, and `scripts/sensitivity.py` for
the z-test and sensitivity harness.
