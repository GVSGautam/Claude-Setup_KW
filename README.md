# Portable AI Stack

My agent setup, stripped of any one employer. Everything here is method, configuration and
hard-won lesson — no company data, no credentials, no customer anything.

**The point:** land at a new company and be productive in an afternoon instead of rebuilding
six months of tuning from memory.

Start with **[`REBUILD.md`](REBUILD.md)**.

---

## What's in here

| Folder | What it holds | Read it when |
|---|---|---|
| **[`00-decisions/`](00-decisions/lessons.md)** | 30+ rules on cost, privacy, memory, agent design, ops | **First.** This is the part that can't be reinstalled |
| [`hermes/`](hermes/) | Hermes runtime: sanitised config, model routing, personas, credential policy, messaging gateway | Setting up Hermes |
| [`claude-code/`](claude-code/README.md) | Plugins, settings, permission patterns, the mature project setup | Setting up Claude Code |
| [`claude-code/memory/`](claude-code/memory/README.md) | Working-style memories — how Claude is told to explain, recommend and lay out work | **Immediately after a restore.** Without it the rebuild behaves like a stranger |
| [`claude-ai-account/`](claude-ai-account/account-surface.md) | claude.ai skills/plugins/connectors re-enable checklist | First week at a new company |
| [`vault/`](vault/) | Knowledge-base scaffolding: scripts, templates, Obsidian config | Building a new knowledge base |
| [`skills/portable/`](skills/portable/) | 27 skills that work anywhere, copied as-is | — |
| [`skills/generic/`](skills/generic/) | 5 skills rebuilt from company-specific originals | — |
| [`reference/agent.md`](reference/agent.md) | A production multi-agent pipeline contract | Designing any unattended agent system |

## The three things worth having

1. **[`hermes/model-routing.md`](hermes/model-routing.md)** — the full routing table plus a
   copy-paste script. A fresh install runs *everything* on your most expensive model. This fixes
   it in one paste.
2. **[`00-decisions/lessons.md`](00-decisions/lessons.md)** — every rule that cost a bad session
   to learn.
3. **[`vault/scripts/sweep.py`](vault/scripts/sweep.py)** — 18 secret/PII detectors, non-zero exit
   so it gates commits. Run it before anything leaves your machine.

## Skills

**Portable (27)** — copied unchanged:
`ai-upskilling-roadmap` · `competitor-news-monitor` · `data-analysis-reporting` · `data-export-and-portability` ·
`document-to-action-items` · `github` · `grounded-citations` · `hermes-agent-skill-authoring` ·
`instagram-reel-extraction` · `interview-drill` · `interview-preparation` · `meeting-action-items` ·
`messaging-platform-building` · `obsidian` · `operations-handoff-documentation` · `personal-spends-tracker` ·
`portable-ai-stack` ·
`product-price-monitor` · `public-speaking-prep` · `resume-drafting-and-review` · `sdlc-review` ·
`teams-meeting-pipeline` · `technical-interview-drill` · `ticketing-funnel-teardown` · `travel-itinerary-siem-reap-planning` ·
`web-app-surface-mapping` · `weekly-review-planning`

**Generic (5)** — rebuilt from company-specific originals, methodology preserved, all identifiers
and real schema removed:

| Skill | Method it carries |
|---|---|
| `campaign-deep-dive` | A/B-vs-control campaign RCA: cohort purity, reason tagging, significance, confounds |
| `funnel-daily-rca` | Unattended daily funnel monitoring + root-cause, quantitative and qualitative arms |
| `sector-news-brief` | Recurring sector briefing: source tiering, dedup, signal bar, delivery |
| `cohort-snapshot` | Recurring cohort performance snapshot by stage/channel/arm |
| `shipping-wall` | Monthly CSV-to-static-dashboard shipping wall |

## Ground rules for this repo

- **No secrets, ever.** Variable *names* only. `.gitignore` blocks `.env`, keys and `auth.json`.
- **No employer data.** No table names, event names, metric values, customer anything.
- **No personal financial data.** The comp-negotiation reference is a method with a blank table.
- Run `python3 vault/scripts/sweep.py .` before every push. It must print `0 hits`.

## Before you leave a job

The Anthropic credential is **employer-provided by choice** — the stack dies when that account is
deprovisioned, and gets re-authed on the new one. That's the accepted tradeoff; the reasoning and
the triggers to revisit it are in
[`hermes/credentials-and-env.md`](hermes/credentials-and-env.md).

Which makes **this repo** the thing that actually carries over. Keep it current.

- [ ] Repo pushed and up to date
- [ ] `gh auth status` shows a **personal** account — not work SSO, or you lose the repo too
- [ ] Gemini key under a personal Google account
- [ ] 2FA recovery codes in a password manager you own
- [ ] **Don't bulk-export work chats or Projects** — company-administered content is company
      property. Your own skills are already here, de-identified

Restoring at the new place: [`REBUILD.md`](REBUILD.md), about an afternoon.
