# Live sources — never trust the temp snapshot for outcomes

## The trap that can invalidate multiple versions of an analysis

A hand-built snapshot table is not a pipeline table. Check its change history / last rebuild
time before using it for anything. It is easy for such a table to be frozen weeks before it
is still being quoted — stale by a wide margin without anyone noticing.

It can undercount outcomes badly, and **unevenly across steps**, because different fields
stop recording on different dates. Illustrative pattern:

| Step | Snapshot (stale) | Live (current) | Undercount |
|---|---|---|---|
| Step 1 | moderate | higher | ~20% |
| Step 2 | low | much higher | ~50%+ |
| Step 3 | low | much higher | ~50%+ |
| Step 4 (web/alt channel) | **0** | **non-zero** | 100% |

A "this channel produces zero of the final outcome" headline can be pure truncation.

**Uneven truncation is worse than uniform staleness**: it deforms step-to-step conversion.
A step-to-step rate can read dramatically lower on the snapshot than on live data, which
moves the "where is the drop" answer to the wrong step.

## Correct pattern: freeze the cohort, re-derive the outcomes

Cohort assignment (who was test/control, channel, source, assignment timestamp) does NOT go
stale — take it from the snapshot. Every **outcome** must come from a live source.

Important: if even one step-boundary comes from a different source than another, the steps
have invisibly different observation windows. Example: if step A's ceiling is a frozen
snapshot date and step B's ceiling is a later live-data date, "step B only among those who
reached step A" will look inflated or deflated purely from a truncation gap that is not a
real funnel drop. Reconcile by running the step-to-step calculation from a single live
source before claiming the step exists.

| Signal | Example live source pattern | Notes |
|---|---|---|
| Early-stage submission | A backend validation table | Use `min(created_at)` with timezone offset applied. Filter soft-deletes. Do NOT filter on a success/status field if the funnel should count the attempt, not just the success |
| Mid-funnel step | A live event stream, named event | |
| Later step | A live event stream, named event | |
| Final conversion | A live event stream, named event | |
| Rejection/ineligibility | A live event stream, named event | Often broader than a stale snapshot's flag — say which you used |
| Agent/contact notes | A live call-results table | Covers ALL campaigns, so scope by cohort AND date |

**Always validate a substitute source before trusting it.** For an early-stage event:
confirm what fraction of the snapshot's flagged users are present in the live source and
how many match within a tight time tolerance (e.g. "100% present, 92% matching within 2
minutes"). Run that check and quote it, or the swap is an assumption.

## Window length interacts with truncation

Applying a short equal window to already-truncated data can produce a **false null** that
looks rigorous (small, non-significant difference). With live data and a longer, still-equal
window the same comparison can become a clearly significant, much larger effect.

Fixing the method while leaving the data stale made the answer worse, not better. Fix both
or neither. Pick the window from the outcome's own latency, then confirm every lead has it.

## Connectivity: multiple numbers, all defensible, pick one and say which

When a vendor reports connectivity higher than your figure, they are usually right and you
are usually quoting a truncated flag. State the grain every time.

| Definition | Use for |
|---|---|
| Unique users reached / users dialled | Reach — matches vendor view |
| A stale snapshot's `connected` flag / all leads | Nothing. Truncated |
| Connected dials / all dials | Efficiency and cost |
| A stale snapshot flag / attempted | Nothing. Truncated |

Diagnostic: if users carry a completed call but the flag says not-connected, check whether
those calls all fall **after** the snapshot build time. If so it is truncation, not a
definition difference.
