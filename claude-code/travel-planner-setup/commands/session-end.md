---
description: Record the session in the journal and commit the work
---

Close out the session cleanly. Do not skip steps — this is what makes the next
session cheap to start.

1. Run `git status` and `git diff --stat` to see what actually changed.

2. Prepend a new entry to `JOURNAL.md` (newest first) using this format:

```
## YYYY-MM-DD — <short session title>
**Did:** what actually got built or changed
**Decided:** decisions made (link the ADR if one was written)
**Blocked:** anything stuck, and on what
**Next:** the single most important next thing
```

Be honest. If something was attempted and failed, write that down — it is more
valuable than a clean-looking log.

3. Update `docs/03-roadmap.md` — tick completed items, move the phase marker if
   a phase boundary was crossed.

4. If any significant decision was made and has no ADR yet, write one now.

5. Stage and commit with a Conventional Commits message. Split into multiple
   commits if the work covers genuinely separate concerns.

6. If a GitHub remote exists, push.

Finish with a two-line summary: what landed, and what the owner should think
about before next session.
