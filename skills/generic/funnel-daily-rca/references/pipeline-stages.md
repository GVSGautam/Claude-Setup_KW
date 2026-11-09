# Pipeline stages — mechanics

Detail behind each of the 8 stages in SKILL.md. Written generically; every
bracketed term is something you fill in for your own funnel (see "Adapting
this at a new company" in SKILL.md).

## 1 · PULL (script)

Query the analytics source with a dedicated service-account credential.
Write the day's pull to `metrics.json` and append one row to an append-only
`history.jsonl` — the trailing history is what DETECT's baselines are computed
from, so losing it breaks every baseline downstream, not just today's post.

No model involvement. Exactness and repeatability are the only requirements.
If the source has a dashboard/board concept that pre-aggregates the common
tiles, hit it once, no retry, and only query the gaps — this keeps call
budgets small without sacrificing coverage.

## 2 · DETECT (script)

Compare each metric against **two baselines**:

- **Same weekday, trailing 4 weeks** — catches a weekly rhythm (weekday vs.
  weekend volume, pay-day effects, etc).
- **Same day-of-month, last month** — catches a monthly/billing-cycle rhythm
  (statement dates, EMI due dates, subscription renewals — anything tied to
  a calendar date rather than a weekday).

Both must be checked. A metric can look normal against one baseline and
anomalous against the other; relying on only one baseline is how real
incidents get missed or false alarms get raised on an ordinary billing-cycle
dip.

A flag fires only when the metric falls **outside both** ranges **and**
clears a **volume floor** — e.g. a 10-percentage-point swing on 30 total
users is not a flag, it's small-sample noise. Pick a floor appropriate to
your funnel's typical daily volume per segment.

Absolute thresholds (e.g. "failure rate must stay under X%") are retained but
demoted to a **weekly structural review**, not a daily flag. A rate that has
sat above threshold for a month is a known condition, not news, and a flag
that fires every single day has stopped functioning as a flag.

## 3 · TRIAGE (script)

Flags are symptoms; **incidents** are what actually get investigated.

- **Cluster** correlated flags by funnel position and time signature, so one
  underlying cause (e.g. a bad release) that depresses three adjacent steps
  produces one incident, not three parallel investigations.
- **Screen each incident** against:
  - the release/deploy log (did something ship in the window?),
  - a holiday/calendar file (is today a known low- or high-volume day?),
  - a partial-data check (are late-arriving events about to backfill and
    quietly fix this on their own?).
- Incidents fully explained by a known cause are **annotated and closed
  without spending an agent call.** This is the single biggest cost lever in
  the whole pipeline — most days, most flags are explained by a release that
  already shipped.

## 4 · LOCALISE (script, not agent)

Sweep **every available breakdown dimension** for the incident's metric —
platform/OS, OS/app version, partner or provider, cohort/tenure, acquisition
channel, entry surface, whatever the product has — and rank each dimension by
how much of the anomaly it **concentrates** (e.g. "92% of the drop sits in
one app version").

Then **recurse inside the winning segment**: re-run the sweep restricted to
that segment, to see if a second dimension concentrates further within it
(e.g. within that app version, is it further concentrated in one partner?).
Stop when nothing concentrates further.

This answers two different questions that a single flat breakdown can't:
- **Who** — which segment is affected.
- **All-or-some** — a segment where ~100% of users fail is a broken build or
  integration; a segment where ~31% fail is an *interaction* between that
  segment and something else (and the something else is worth chasing).

This stage used to be the agent's in earlier versions of this kind of
pipeline. Moving it to code made it exhaustive and cheap every day, instead
of thorough on a good day and shallow on a tired one — a sweep over N
dimensions × recursion is trivial for code and expensive/unreliable for an
agent to do by hand.

## 5 · INVESTIGATE (agent)

Receives one localised anomaly (metric, segment, magnitude, time window) and
spends its **entire budget** on the one question code cannot answer: **why**.

- Reads error-code semantics, event sequences, anything qualitative the
  localisation step can't interpret on its own.
- Returns a structured finding: `{cause, confidence, evidence}`.
- **Read-only.** Cannot write anywhere, cannot exceed its budget.
- **Escalates to 5b** on: low confidence, a repeat/recurring incident, or an
  explicit human request in the thread (e.g. a reply like "dig deeper").

## 5b · QUALITATIVE RCA (agent, escalation only)

Two different shapes, pick whichever fits the incident:

**A. Diverging-cohort path comparison** (when you have event-level journey
data). Code builds two cohorts — users who reached the step before the drop
but went no further, and converters from a healthy comparison window — then
pulls each cohort's forward path from the platform's own flow/path report
(aggregated, not raw-exported). The agent reads where the two paths diverge:
what preceded abandonment, time gaps between steps, retry loops, interleaved
errors. Output posts as a thread reply, never in the main channel — it's a
deep-dive, not a headline.

**B. Ticket/chat classification** (when the funnel step maps to a support
contact — e.g. a deletion flow, a complaint flow, a failed-payment flow).
See `references/qualitative-rca.md` in full — this is substantial enough to
also run as its own standalone recurring skill, not only as an escalation.

## 6 · COMPOSE (agent)

Decides **what the post should say and in what order** — quiet day vs.
incident day, which sections to include, which to omit. Writes the prose.

**Emits slot references, never digits** — e.g. `{{funnel.step2.yday}}`, not
"42%". This is the mechanical enforcement of "no agent emits a number": the
agent cannot get a number wrong because it never writes one.

## 7 · VERIFY (script)

Resolves every slot reference against the same computed data COMPOSE was
given. **Blocks the post** on:
- any slot that fails to resolve,
- any directional claim in the prose ("dropped", "improved", "up") that
  contradicts the underlying number it's paired with.

This is the check that makes "no agent emits a number" actually safe rather
than just a style preference — a hallucinated direction gets caught here,
every time, before anything reaches a human.

## 8 · POST + LOG (script)

Posts the resolved message. Records the run (inputs, flags, incidents,
verdicts) for the weekly tuner. Collects whatever reaction signal is
available (emoji reactions, thread replies, a human correction) against each
diagnosis, so TUNE has something to learn from.

## Standing processes (not part of the daily run)

**HEARTBEAT.** If no post has gone out by the expected time, raise an alarm
on a **separate** channel/destination from the one the daily post uses. An
unattended job that fails silently is strictly worse than no job at all —
nobody notices it's broken until someone asks why they haven't seen a number
in two weeks.

**TUNE (agent, weekly).** Reads the accumulated reaction/outcome log and
proposes threshold changes as a diff. **Cannot write `thresholds.yaml`
itself** — a human approves the diff. This keeps threshold review a one-line
read in a PR, not a conversation that only happens when someone remembers to
have it.

## Budgets and stopping, in detail

Three caps per investigation, **enforced in code**: queries, passes,
wall-clock. The daily post goes out at its scheduled time regardless of
whether an investigation finished — a late, more-complete answer is not worth
missing the post.

A progress test runs between every pass:
- **Novelty** — hash the query spec; a repeat of a query already run this
  session is refused outright.
- **Narrowing** — did this pass shrink the affected population or move
  confidence in either direction? If neither, the pass bought nothing and
  counts against the unproductive-pass counter.
- **Two unproductive passes force a pivot**, not a third attempt at the same
  method.

**Pivot ladder** — when one method is exhausted, move down the ladder rather
than stop:
```
segment sweep → time-shape → sequence comparison → cross-funnel check
```
The last rung is cheap and worth reaching early: if multiple unrelated
funnels moved together at the same time, the cause is platform-wide, not
specific to the funnel you're watching — and that's a one-query check.

**Inconclusive is a valid verdict.** When the ladder runs out without an
answer, post the inconclusive status with its reasoning and, critically, the
**ruled-out list** — this is the part with real value, since it's work nobody
else has to repeat tomorrow:
```
Status: inconclusive — 3 passes, 9 queries, search exhausted
Ruled out: no segment concentration above 40%
           no release in window
           other funnels normal — not platform-wide
Best hypothesis: <stated, low confidence>
To resolve: needs <data this agent cannot reach>
```

**The stop condition lives in the loop, not the prompt.** The investigating
agent proposes its next query; a code-side supervisor checks it against
novelty, progress and budget, then either allows it, forces a pivot, or ends
the pass and demands the structured finding. An agent asked to judge whether
*it itself* is being productive is the worst available judge of that — this
decision has to sit outside the agent.

**Budget allocation.** Split the daily budget across all open incidents up
front, with a floor per incident, so the first incident discovered in a run
cannot consume the whole budget and starve a third incident that arrives
later in TRIAGE.
