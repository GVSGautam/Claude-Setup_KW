---
description: Load project state and orient before starting work
---

Orient yourself before doing anything else.

1. Read `JOURNAL.md` — the most recent entry only.
2. Read the current phase in `docs/03-roadmap.md`.
3. Read `docs/00-vision.md` if it has been filled in.
4. Run `git log --oneline -8` and `git status --short`.
5. Check for any ADR in `docs/decisions/` with status `Proposed` — those are
   unresolved questions.

Then report back in **under 10 lines**:

- **Where we are:** current phase, and the last thing that got done
- **Uncommitted work:** anything dirty in the working tree
- **Open questions:** proposed ADRs or blockers from the journal
- **Suggested next step:** one concrete thing, with a reason

Do not start working. Wait for the owner to confirm or redirect.
