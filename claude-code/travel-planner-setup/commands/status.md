---
description: Honest health check on the project
---

Give the owner a straight assessment of where the project actually stands.
Optimism is not helpful here. If something is drifting, say so.

Gather: `git log --oneline -20`, `git status`, the roadmap phase, the journal's
last 3 entries, and all ADRs with their statuses.

Report:

**Progress** — what phase we're in, and whether the pace matches the plan.

**Drift** — is the work still serving `docs/00-vision.md`? Has anything been
built that isn't in the spec? Has anything in the spec been quietly dropped?

**Debt** — shortcuts taken that will cost later. Be specific and name the file.

**Risk** — what is most likely to derail this project. Include non-technical
risks: Play Store approval, a dependency that could disappear, scope, or the
owner's available time.

**Docs health** — is `CLAUDE.md` still accurate? Are there decisions in the
git history that never got an ADR? Is the journal current?

**The one thing** — if only one thing gets done next, what should it be, and
why that over the alternatives?

Keep it under 30 lines. Lead with anything the owner would not want to hear.
