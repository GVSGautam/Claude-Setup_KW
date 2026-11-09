# Qualitative RCA — turning free text into a signal you can join to the funnel

The counterpart to `pipeline-stages.md`'s stage 5b: what to do when the
numbers alone say *that* something moved but not *why*, and the explanation
has to come from free text — support tickets, cancellation/deletion reasons,
in-app chat transcripts. Written generically; every bracketed term is
something you fill in for your own support stack and funnel.

## When this runs

- As stage 5b(B) of the daily funnel RCA, when a flagged funnel step maps to
  a support contact (a cancellation flow, a failed-payment flow, a deletion
  flow) and the quantitative investigator's confidence is low.
- As its own standalone recurring job — a periodic "why are people leaving /
  cancelling / deleting" RCA — independent of any one day's anomaly.

Either way, the method is the same: define the population, build a reason
taxonomy, sample and tag it, report the capture rate honestly, then decide
whether it changes the quantitative verdict.

## Step 0 — Split the population before you read a single ticket

A single support bucket (e.g. "account deletion," "cancellation,"
"downgrade") very often contains two or more genuinely different intents
that must never be blended into one number:
- users who had the product and are actively leaving it (the real churn/
  dissatisfaction signal),
- users who never got in — rejected, blocked, or stuck at an earlier gate,
  and are asking to be removed/erased rather than to churn,
- regulatory/data-erasure requests, which can overlap either of the above
  but has a distinct, often non-negotiable cause (the user is exercising a
  legal right, not reporting a product problem).

Look at the bucket's own sub-category/tag field first, but expect it to
undercount — a bucket defined by a single coarse category routinely contains
all of the above mixed together, and the sub-category values drift over time
as support teams change tag names. Before each run, re-inventory what
distinct tag values actually appear in the current window and recheck that
your split logic still covers them; new variants get silently dropped into
"other" otherwise.

Report each population's findings as its own section. Never combine them
into a single headline reason mix — the "why" for a rejected user and an
active user's deletion request are rarely the same story, and averaging
them produces a mix that describes neither population accurately.

## Step 1 — Measure reason capture before anything else

In almost every real support dataset, only a minority of contacts in a
given bucket actually state a reason. A bot-driven flow typically confirms
*that* the user wants to cancel/delete/downgrade before ever asking *why*,
and by the time it asks, most users have already disengaged. Expect capture
rates in the low tens of percent, not the majority, and treat whatever the
real number is as a **headline finding to report prominently**, not a
footnote buried after the reason table.

This matters because the reason-bearing subset is not a random sample of
the population — it skews toward people engaged or frustrated enough to
type an explanation. State this skew explicitly every time the reason mix
is reported: "of the N% who gave a reason" is a mandatory qualifier on every
percentage in the reason table, not optional phrasing.

## Step 2 — Build and maintain a stable reason taxonomy

Do not invent categories from scratch every run. Keep a living taxonomy
file, seeded from the last run's observed mix, and:
- **add a category when the data clearly shows a cluster that doesn't fit
  anywhere** — don't force new phenomena into old buckets just to avoid
  taxonomy churn,
- **re-derive the ranked mix every run rather than assuming it's stable** —
  the relative order of reasons drifts over weeks/months (something that
  was the #1 stated reason in one run can fall to a three-way tie a few
  months later), and a taxonomy that only ever gets added to, never
  re-ranked, will understate real shifts,
- keep 1–3 short paraphrased pieces of evidence per category rather than
  verbatim long quotes — enough for an auditor to sanity-check the bucket,
  not a privacy-sensitive transcript dump.

A reasonable minimum taxonomy almost always includes: active
disengagement/no longer needed, a prior service failure (e.g. "I already
asked for this and nothing happened" — a signal about support quality, not
about the original product), being blocked/rejected/stuck upstream of the
product entirely, a cost or value complaint (fees, promised rewards not
delivered, pricing confusion), an identity/verification/compliance failure,
a technical defect, privacy/data concerns, and a product-fit mismatch
(wanted X, got routed to Y). Expect your own data to need 2–4 more specific
to the product.

## Step 3 — Sampling strategy and sample size

- Pull the full reason-bearing subset when it's small enough to read in
  context (low hundreds); for anything larger, sample rather than reading
  everything — a few hundred reason-bearing items is generally enough to
  rank a reason mix with usable confidence, and reading thousands buys
  little extra signal for a lot more cost.
- When a bucket is large enough to need batching, split into fixed-size
  batches (a size that fits comfortably in one reasoning pass — large
  enough to amortize overhead, small enough that a read is still careful,
  not skimmed) rather than one giant pull that gets skimmed or spills to a
  file nobody re-reads in full.
- Use a keyword/phrase pre-filter to narrow a large raw-text field down to
  likely reason-bearing rows before classification, but treat it as a
  recall aid, not a ground truth: expect a real false-positive rate (a
  keyword present with no actual stated reason behind it — sarcasm,
  unrelated mention, boilerplate). Classify those as "no reason given"
  rather than force-fitting them into a category because they matched a
  keyword.
- Tune the keyword list after every run instead of treating it as fixed —
  language drifts (new slang for the same complaint, a product feature
  being renamed) and a stale keyword list quietly loses recall over time.
- When sampling (vs. reading the full reason-bearing subset), stratify by
  whatever split Step 0 established, and by time within the window — a
  pure recency-weighted sample will overrepresent whatever just happened
  and underrepresent a steady-state baseline reason.

## Step 4 — Inter-rater consistency when tagging

A single pass of classification (by one agent/person, in one sitting) is
usually good enough for a routine recurring run, but build in a consistency
check rather than trusting it blindly:
- **Spot-check a small overlap sample** (e.g. 10–15% of a batch) tagged
  twice — either by a second pass some time later, or by a second
  rater/agent — and compute simple agreement (do the two tags match) rather
  than skipping straight to a weighted statistic; agreement below roughly
  80% on the overlap sample is a sign the taxonomy's category boundaries are
  ambiguous, not that the rater is careless — fix the taxonomy definitions
  first.
- **Write a one-line operational definition for every category** before
  tagging starts (not after disagreements surface) — "service failure"
  needs a concrete rule like "user states they already requested this
  outcome before and it wasn't actioned," not just a label, or two raters
  (or the same rater on two different days) will split borderline cases
  differently.
- **Log every borderline call** (where a ticket plausibly fits 2+
  categories) as its own list, separate from the main tally — if that list
  grows large relative to the clearly-tagged set, it's telling you the
  taxonomy needs a split or a merge, not that the data is messy.
- Re-run the overlap check whenever the taxonomy changes meaningfully (a
  category added, split, or redefined) — consistency measured against an
  old definition doesn't carry over to a new one.

## Step 5 — Separate the stated reason from the actual cause

The text a user types is the *stated* reason, and it is frequently not the
*actual* cause — treat these as two different fields, not one:
- A user citing "I don't use this anymore" may actually have been blocked
  by an upstream failure (a broken feature, a confusing step) that made the
  product unusable well before they decided to leave — the stated reason is
  disengagement, the actual cause is the earlier failure, and only the
  latter is actionable.
- A user citing a cost/fee complaint may be reacting to a miscommunication
  (a promised benefit not delivered, unclear pricing copy) rather than the
  underlying price itself — fixing the price doesn't fix a comms problem,
  and vice versa.
- Where the text gives enough detail to infer an actual cause distinct from
  what the user said, keep a second field for it, and prefer the actual
  cause when deciding what's actionable; keep the stated reason as the
  verbatim-adjacent record of what the user said in case the inference is
  wrong.
- When a ticket is flagged under Step 0 as "prior service failure" — the
  user explicitly says they already tried to get this resolved and it
  wasn't — treat that as evidence about support/process quality, separate
  from whatever the original product complaint was underneath it. This
  category routinely sits near the top of a reason mix and is often missed
  because it looks, on the surface, like whatever the user originally
  complained about rather than a distinct operational failure.

## Step 6 — Join qualitative tags back to the quantitative funnel

A reason taxonomy is most useful once it's connected back to where in the
funnel the affected users actually came from, not read in isolation:
- Join the reason-bearing (and ideally the whole classified, not just
  reason-bearing) ticket population back to the funnel/cohort data on
  whatever user identifier both sides share, to get each ticket's entry
  cohort, vintage, and the funnel stage/segment they were in before
  contacting support.
- This turns "11% of active-deletion tickets mention rewards" into
  something checkable: do reward-driven deletions cluster in a specific
  acquisition cohort, signup channel, or time window the quantitative side
  already flagged? If yes, that's corroboration, not just a parallel
  observation.
- Keep this join aggregate/cohort-level wherever a data-residency or privacy
  constraint requires it (see guardrails in the main SKILL.md) — the value
  is in which segment a reason concentrates in, not in resolving to
  individual users.
- This join is the mechanism that lets stage 5 (quantitative investigate)
  and stage 5b (qualitative) actually talk to each other instead of
  producing two disconnected write-ups.

## Step 7 — When a qualitative signal should escalate a quantitative anomaly, and vice versa

**Qualitative → escalate quantitative:**
- A reason category that was previously minor jumps sharply in share or
  absolute count within the window a quantitative anomaly was already
  flagged in — this is the strongest form of corroboration available and
  should raise an otherwise "inconclusive" quantitative verdict to a
  confident one.
- A new reason category appears that didn't exist in the taxonomy before
  (a specific, newly recurring complaint) — even before it's a large share,
  the *novelty* is itself a signal worth surfacing, since reason mixes
  otherwise drift slowly.
- The "prior service failure" or equivalent operational-failure category
  rises — this means the problem is compounding (the original issue plus a
  support process that isn't resolving it), which changes the urgency
  independent of its size relative to other categories.

**Quantitative → escalate qualitative (pull a qualitative read even though
nothing in support volume looks unusual):**
- A localised quantitative anomaly (stage 4 of the main pipeline) concentrates
  heavily in one segment but the investigator's automated read (error codes,
  event sequences) comes back inconclusive — pull a reason/ticket sample for
  that specific segment rather than the whole population; a cause invisible
  in aggregate telemetry is often stated plainly by the small number of
  users who bothered to contact support about it.
- A metric looks fine in aggregate but a qualitative scan (routine periodic
  read, not anomaly-triggered) turns up a new recurring complaint — this is
  a legitimate escalation path to open a quantitative investigation even
  with no quantitative trigger, since complaint volume is usually a lagging
  and undercounted signal relative to when a problem actually started.

**Neither should be trusted alone.** A quantitative dip with no supporting
qualitative signal is not necessarily false — remember the reason-bearing
subset is a small, skewed fraction of the real population, so silence in
support text is weak evidence of anything. Conversely, a qualitative signal
with no quantitative move behind it may just mean the affected population is
too small to clear the funnel's volume floor; report it as a qualitative-only
finding rather than inflating it into a funnel-level claim it can't support.

## Common pitfalls

- Reporting a reason mix as if it describes the whole population instead of
  only the reason-bearing (and keyword-filtered-positive) subset.
- Blending genuinely different intents (active churn vs. rejected/blocked
  vs. regulatory erasure) into one combined reason table.
- Treating a keyword match as a confirmed reason without a "no reason given,
  false positive" fallback bucket.
- Letting the taxonomy only grow, never re-rank — missing a real shift
  where an old top reason has quietly fallen behind newer ones.
- Skipping the inter-rater overlap check and discovering only much later
  that two tagging passes disagree on where category boundaries sit.
- Conflating stated reason with actual cause in the output, so the
  "actionable" list is really just a list of surface complaints.
- Reading verbatim long quotes into a shared report instead of short
  paraphrases — unnecessary exposure of what should stay a private support
  transcript.
