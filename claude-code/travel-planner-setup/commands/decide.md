---
description: Work through a significant decision and record it as an ADR
argument-hint: [the decision to make, e.g. "which database"]
---

Help the owner make this decision: **$ARGUMENTS**

Work through it properly. Do not jump to an answer.

**Step 1 — Frame it.** State the decision in one sentence. Name the real
constraints: what does the vision require, what does the budget allow, what
does the timeline allow, what skills are available?

**Step 2 — Check whether it's actually an ADR.** If this is cheap to reverse
(an afternoon's work), say so, make the call, and stop. Don't ceremonialise a
small decision.

**Step 3 — Research if needed.** For anything with real consequences, look up
the current state of the options. Do not rely on memory for versions, pricing,
platform requirements, or anything Google/Apple controls. Cite sources.

**Step 4 — Lay out 2–3 real options.** For each: what it makes easy, what it
makes hard, what it costs, and what it costs to get out of it later. No
strawman options.

**Step 5 — Recommend one.** Clearly, with the honest reason. Say what would
have to be true for you to change your mind.

**Step 6 — Wait.** The owner decides.

**Step 7 — Once decided,** write the ADR to `docs/decisions/` using the next
sequential number and the template in ADR-0001. Record the options that were
rejected and why — that reasoning is the most valuable part of the file.
