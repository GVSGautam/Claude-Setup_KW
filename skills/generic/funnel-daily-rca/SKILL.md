---
name: funnel-daily-rca
description: "Use when standing up funnel RCA. Builds 8-stage pipeline."
version: 1.0.0
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [analytics, rca, funnel, monitoring, automation, anomaly-detection]
    category: generic
    related_skills: [data-analysis-reporting]
---

# Funnel Daily RCA

Stand up an unattended daily job that watches a conversion funnel, decides whether
anything moved, works out why, and posts a short verdict — on most days, one line
and a table. This is the generalised, company-agnostic form of a mature pipeline
run in production at a prior employer; it folds in a second, qualitative arm for
reading support-ticket / chat text when the numbers alone can't explain a move.

**Core principle, enforced in code, not convention:**

> Code for what must be exact; agents only where judgement is needed.
> No agent in this pipeline ever emits a number. An agent chooses which figure
> to show and what it means. Code fills every slot.

Everything that can be computed deterministically — baselines, flags, segment
concentration, slot values in the final post — is a script. Agents are used only
for the two steps that genuinely require judgement: **why did this happen**, and
**what should the post say and in what order**.

## When to use this

- You're setting up recurring (usually daily) monitoring of a multi-step
  conversion funnel at a new company, and want it to page a human only when
  something real happened.
- You want the qualitative counterpart — a recurring RCA over support
  tickets/chat transcripts — to explain the "why" when the funnel numbers
  alone are silent on cause (e.g. users dropping off for a stated reason).
- You're migrating or reproducing this kind of pipeline and need the method,
  not a specific company's event names, dashboards or channels (those must
  never travel — see "Adapting this at a new company" below).

## What's in this repo, once built

```
agent.md                 the contract: what runs, in what order,
                          what each part may and may not do
agents/
  investigator.md         role · goal · tools · budget · stop condition
  composer.md
  tuner.md
skills/
  analytics-manual.md     event names, connector/API pitfalls, data gotchas
  post-format.md          the post template and its slots
scripts/
  pull · detect · triage · localise · supervise · verify · post
config/
  thresholds.yaml          the only place a number lives
  known_causes.yaml         release log, holiday calendar
```

| Term | What it is |
|---|---|
| **Script** | Code. Same answer every time. |
| **Skill** | A reference file an agent loads when needed. A manual on the shelf — it does not act. |
| **Subagent** | A worker with its own task, tools, budget and memory. Acts. |
| **`agent.md`** | The contract governing which of the above runs when, and what each may do. |

Keep schema quirks, date logic, thresholds and the post template in **separate
files**, not one giant prompt. A single sprawling instruction file mixing all of
these together is the main maintenance failure mode of early versions of this
kind of job — when the API changes a field name, you want to edit one skill
file, not re-read a 300-line prompt to find the right paragraph.

## The pipeline (8 stages)

| # | Stage | Type | Does |
|---|---|---|---|
| 1 | PULL | script | Query the analytics source with a service account; write `metrics.json`; append to `history.jsonl`. |
| 2 | DETECT | script | Compare every metric against **two baselines** (see below) + a volume floor. |
| 3 | TRIAGE | script | Cluster correlated flags into incidents; screen against known causes; close what's explained. |
| 4 | LOCALISE | script | Sweep every breakdown dimension, rank by concentration, **recurse** inside the winning segment. |
| 5 | INVESTIGATE | **agent** | Given a localised anomaly, find *why*. Read-only, budgeted. Escalates to 5b on low confidence. |
| 5b | QUALITATIVE RCA | **agent** (escalation) | Diverging-cohort path comparison, or ticket/chat classification — see below. |
| 6 | COMPOSE | **agent** | Decides what the post says and in what order. Emits slot references, never digits. |
| 7 | VERIFY | script | Resolves every slot. Blocks on any unresolved reference or any claim contradicting the data. |
| 8 | POST + LOG | script | Posts, records the run, collects reactions against each diagnosis for the weekly tuner. |

Full mechanics for each stage — baseline math, triage clustering, localisation
sweep, budgets, pivot ladder, inconclusive verdict, heartbeat, weekly tuner —
are in `references/pipeline-stages.md`. The qualitative/support-ticket arm
(stage 5b's second mode, and its own standalone recurring job) is in
`references/qualitative-rca.md`.

## The agents

| Role | Decides | Cannot |
|---|---|---|
| **Investigator** | why an incident happened | emit a number · write anywhere · exceed budget |
| **Qualitative RCA** | what the support/chat signal says, and how representative it is | treat a reason-bearing subset as the whole population |
| **Composer** | what to say, and in what order | emit a number |
| **Tuner** | whether a miss is a bad threshold or a one-off | change a threshold |

## Non-negotiables carried from the mature version

These are the parts that took real incidents to learn. Do not simplify them away.

- **Dual-baseline anomaly detection.** Compare each metric against (a) the same
  weekday over the trailing four weeks, and (b) the same day-of-month last
  month (or whatever the local billing/settlement cycle is). Use both —
  one baseline catches a weekly rhythm, the other catches a monthly/billing
  rhythm, and a metric can clear one while failing the other. A flag requires
  the metric to fall outside **both** ranges, **and** clear a volume floor —
  a 10pp move on 30 users is noise, not a flag.
- **Flags vs. incidents.** Flags are symptoms. Correlated flags get clustered
  by funnel position and time signature into one incident before anything is
  investigated, so one root cause cannot spawn four parallel investigations.
- **Recursive segment localisation.** Sweep every available breakdown
  dimension (platform, app version, partner/provider, cohort/tenure, entry
  surface — whatever the product has), rank each by how much of the anomaly
  it concentrates, then recurse *inside* the winning segment until nothing
  concentrates further. This is what tells you *who* and *all-or-some*: a
  segment where 100% of users fail is a broken build; one where 31% fail is
  an interaction with something else. Do this in code — exhaustive and cheap
  — not by asking an agent to eyeball a breakdown table.
- **Agent budgets: queries, passes, wall-clock.** All three enforced in code,
  per investigation, per run. A progress test runs between every pass:
  - **Novelty** — hash the query spec; refuse an exact repeat this session.
  - **Narrowing** — did the pass shrink the affected population or move
    confidence? If neither, it bought nothing.
  - Two unproductive passes force a pivot, not a third attempt.
  The stop condition lives in the loop (a code-side supervisor), never in the
  prompt — an agent asked whether it's being productive is the worst
  available judge of that.
- **The pivot ladder.** When one method is exhausted, move down the ladder
  rather than stopping: `segment sweep → time-shape → sequence comparison →
  cross-funnel check`. The last is cheap and worth reaching early — if every
  funnel moved together, it isn't this funnel.
- **Inconclusive is a valid verdict**, and it posts with its reasoning and a
  ruled-out list (the valuable part — work nobody has to repeat):
  ```
  Status: inconclusive — 3 passes, 9 queries, search exhausted
  Ruled out: no segment concentration above 40%
             no release in window
             other funnels normal — not platform-wide
  Best hypothesis: <stated, low confidence>
  To resolve: needs <data this agent cannot reach>
  ```
- **Slot-based composition.** The Composer writes prose with slot references
  (e.g. `{{funnel.step2.yday}}`), never a literal digit. VERIFY resolves every
  slot from the same computed data COMPOSE saw, and blocks the post if a slot
  is unresolved or a directional claim ("dropped", "up") contradicts the
  underlying number.
- **Heartbeat alarm.** If no post goes out by the expected time, that silence
  itself raises an alarm on a separate channel. An unattended job that fails
  silently is worse than no job.
- **Weekly threshold tuner.** A separate agent reads the accumulated reaction/
  outcome log and proposes threshold changes as a **diff a human approves**.
  It can read history and suggest; it cannot write `thresholds.yaml` itself.
  Thresholds live in exactly one config file so this review stays a one-line
  diff, not a grep through code.

## Guardrails

1. **Own credential per service.** Never reuse one token across services.
2. **Read-only everywhere.** No agent writes to the source system or a threshold file.
3. **Every number traces to source.** Writers emit slots; code fills them.
4. **Directional claims are verified** against the data, or the post is blocked.
5. **Call budget per run and per day.** On breach, degrade to "flagged, not
   investigated" — never overspend, never fail silently.
6. **Progress enforced in code**, not in the prompt.
7. **No retry on schema-validation errors** — only transient/network failures
   get one retry. A failing dashboard/report call is not retried a second time.
8. **Data residency configurable.** When required, aggregate queries only —
   no raw per-user export.
9. **Heartbeat** — the pipeline reports its own silence.

## Adapting this at a new company

Before writing a single script, identify:

1. **The funnel steps.** Write down the exact ordered list of events/states
   that define the funnel you're watching (e.g. view → click → eligible →
   submit → success). Get this from whoever owns the product surface, not
   from guessing at event names.
2. **The event source.** Where do funnel events actually live and how do you
   query them without a human in the loop — an analytics product's API
   (Mixpanel/Amplitude/GA4/etc.), a warehouse table, or an internal metrics
   service? Confirm: residency constraints, rate limits, what query shapes
   are and aren't supported (funnels/retention/flows vs. raw export only),
   and how far back data is reliably backfilled.
3. **The breakdown dimensions available.** What can you segment by for
   LOCALISE — platform/OS, app version, partner/provider, cohort/tenure,
   acquisition channel, entry surface? Confirm each dimension's property name
   and whether it's populated consistently (some are null pre- or
   post-migration — check before trusting a breakdown).
4. **Where the release log lives.** TRIAGE needs a release/deploy log and a
   holiday calendar to auto-close incidents that are already explained. If
   neither exists in machine-readable form, start one — even a hand-maintained
   YAML file beats having every incident re-investigate a known deploy.
5. **The support/ticket data source**, if standing up the qualitative arm —
   see `references/qualitative-rca.md` for what to check before trusting it
   (dead tables, boolean-vs-numeric columns, epoch junk rows, CDC lag).
6. **Where "done" posts and where silence pages.** Pick the two channels/
   destinations before writing POST — they must differ, or the heartbeat
   alarm has nowhere useful to fire.

Write every company-specific fact you learn — event names, field quirks, query
syntax gotchas, channel IDs, thresholds — into the **skills/** and **config/**
files, never into `agent.md` or the agent prompts themselves. That's the whole
point of the decomposition: the contract and the agents are portable; only the
manual and the config are local.
