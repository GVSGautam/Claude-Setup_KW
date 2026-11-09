# Data requirements — the shape this method needs

This method is table/schema-agnostic. It only needs data shaped like the below, regardless
of what warehouse, catalog, or event system it comes from.

## Core entity: one row per contacted user (the "funnel" or "contact" table)

Minimum columns:

- **User/lead id** — unique per contacted (or control) individual.
- **Assignment timestamp** — when the user entered the campaign/was assigned to an arm.
  This is the anchor for every observation window.
- **Treatment/control flag** — which arm (test/control), and if there are sub-arms (e.g.
  human-agent vs automated), which one.
- **Channel/platform flag** — e.g. app vs web, voice vs SMS. Validate this against a second
  system before trusting it (see SKILL.md "never do these").
- **Acquisition source / partner** — coarse is fine as a first cut, but check for a finer
  tag (e.g. UTM-style) elsewhere for cohort-purity checks.
- **Per-step outcome flag + timestamp**, one pair per funnel step (e.g.
  `step1_submitted` / `step1_ts`, `step2_entered` / `step2_ts`, ...). Flags are often
  **narrower** than "timestamp is not null" (e.g. a flag might require additional validation
  beyond just submission) — decide which you mean and keep it consistent across the whole
  analysis; mixing them is how two workbooks end up disagreeing by exactly the gap between
  definitions.
- **Pre-contact conversion flag** — did the outcome already happen before first contact.
- **Policy/eligibility flags** — e.g. `policy_run`, `rejected`, `serviceable` — whatever
  gates progress independent of persuasion.
- **Contact activity summary** — attempted / connected, at minimum, ideally per-attempt.

## Secondary entity: one row per contact attempt (the "calls"/"sends" table)

- **User/lead id** — joins back to the core entity.
- **Attempt number.**
- **Contact status** — connected / failed / busy / no-status(NULL). Treat NULL as its own
  uncertainty bucket, not as a zero.
- **Outcome/disposition text or code** — vendor-provided free text or categorical result.
  Expect it to be messy/overloaded (see `references/reason-tagging.md`).
- **Call/contact duration** — helps distinguish a genuine connect from an immediate
  disconnect.
- **Contact timestamp** — ideally an event time, not just a batch write time (see
  `references/live-sources.md` and `references/batch-vs-realtime.md`).
- **Vendor/agent id** — needed to scope vendor-level comparisons and spot vendor-specific
  data gaps.

## Tertiary entity: raw agent/contact notes

- **User/lead id.**
- **Note/transcript text** (free text, or vendor-coded disposition reasons).
- **Timestamp** — used to derive which step the user was at when the note was taken; this
  should come from the same live sources as the per-step outcomes above, not from a stale
  snapshot (see `references/live-sources.md`).

## General data-quality checks to run regardless of schema

- **Freshness** — when was each source table/table-snapshot last rebuilt. Hand-built
  snapshot tables are the biggest risk; check their rebuild history before trusting them for
  outcomes (cohort assignment is the one thing safe to take from a snapshot).
- **Flag vs timestamp semantics** — confirm whether a "done" flag means "attempted" or
  "succeeded", and whether that matches what the timestamp field implies.
- **Event naming overlap** — a single free-text or event-name field can carry two distinct
  meanings (e.g. "rejected" meaning policy rejection vs "rejected" meaning the customer
  declined the call). Build negative-lookahead filters explicitly; do not assume a keyword
  match is unambiguous.
- **Multiple sources of truth for similar signals** — e.g. a funnel table's own
  "connected" flag vs a call-level table's distinct "completed" users not agreeing. Pick one
  per output and say which.
- **Join scope** — scope any per-user joins (e.g. to a notes table) to the user's own
  assignment window; otherwise rows from other campaigns or periods leak in.
- **Date-arithmetic quirks** — some warehouse SQL dialects require explicit casts for
  date-offset literals (e.g. a literal day-offset defaulting to a floating type instead of
  an integer). Verify this once per warehouse and note it if so.
- **Known gaps** — document any recurring data gaps (e.g. a given day of the week or month
  consistently missing from a source, suggesting a scheduled job skipped it).
