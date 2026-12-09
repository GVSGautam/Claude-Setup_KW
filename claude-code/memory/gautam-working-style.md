---
name: gautam-working-style
description: "Gautam wants architecture decisions and trade-offs explained, not code syntax; always give a recommendation"
metadata: 
  node_type: memory
  type: feedback
  modified: 2026-08-02T07:59:40.159Z
---

**Updated 2026-08-02:** Gautam is **learning app and web development while
building** and asked to have things explained as we go — how an API works under
the hood, why a pricing tier is shaped the way it is, what an architecture buys
us, what a pipeline step actually does.

**Why:** He isn't trying to become a programmer. He wants to stop treating the
stack as a black box so he can judge decisions himself. A verdict without its
machinery leaves him unable to evaluate the next one.

**How to teach:**
- Explain the machinery, not just the conclusion.
- Define each term on first use (API, endpoint, SKU, cache, token, latency) —
  one clause is enough; don't re-explain later.
- Use real numbers, not "it's cheap."
- Walk a concrete example (Jodhpur) rather than "a destination."
- Say what the rejected alternative would have cost.
- Flag honest uncertainty and how we'd resolve it.
- Long explanations go in `docs/learning/` in the repo, short version in chat —
  he shouldn't have to scroll back through history to find how something works.

Still true: explain architecture and trade-offs, **not** code syntax line by line.

**How to apply:**
- At a real fork: state the choice, give 2–3 options, **recommend one**, and say
  what it costs to reverse later. Never hand over a menu with no recommendation.
- Routine, cheap, reversible decisions: just make them and note in one line.
- He asked to be pushed back on: scope creep, building before validating,
  over-engineering, and shipping without analytics. Raise once, then respect
  his call.
- He sends reference material mid-turn (articles, screenshots of skill lists)
  and expects it evaluated on merit — say plainly which items are already
  covered, which aren't real, and which are worth adding.

Related: [[app-project]]
