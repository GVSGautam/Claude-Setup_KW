# Daily Funnel Monitor — `agent.md`

Conversion-funnel monitoring and root-cause analysis for a credit-card EMI funnel. Runs unattended, every morning.

## Purpose

Answer three questions before anyone opens a dashboard: **did conversion move, at which step, and why.** Silence is the expected output — on most days the post is one line and a table.

## Trigger

GitHub Actions cron, 04:20 UTC / 09:50 IST. No laptop, nobody presses go. Secrets live in the repository secret store, one credential per service.

## Design principle

> Code for what must be exact; agents only where judgement is needed.

Enforced mechanically, not by convention: **no agent in this pipeline ever emits a number.** An agent chooses which figure to show and what it means. Code fills every slot.

## What's in this repo

`agent.md` is the contract, not the system. One long instruction file holding schema quirks, date logic, thresholds and post format together was the main maintenance failure of the previous version; the decomposition is the fix.

```
agent.md                 the contract: what runs, in what order,
                         what each part may and may not do
agents/
  investigator.md        role · goal · tools · budget · stop condition
  composer.md
  tuner.md
skills/
  analytics-manual.md    event names, connector pitfalls, eligibility split
  post-format.md         the post template and its slots
scripts/
  pull · detect · triage · localise · supervise · verify · post
config/
  thresholds.yaml        the only place a number lives
  known_causes.yaml      release log, holiday calendar
```

| Term | What it is |
|---|---|
| **Script** | Code. Same answer every time. |
| **Skill** | A reference file an agent loads when needed. A manual on the shelf — it does not act. |
| **Subagent** | A worker with its own task, tools, budget and memory. Acts. |
| **`agent.md`** | The contract governing which of the above runs when, and what each may do. |

The analytics manual is loaded by both the Investigator and the Journey RCA pass — one copy of the hard-won knowledge, shared, rather than duplicated into every prompt. Thresholds sit in `config/` so the weekly Tuner can propose a one-line diff a human approves in seconds; scattered through code, that loop becomes a code review and stops happening.

## Pipeline

| # | Stage | Type |
|---|---|---|
| 1 | PULL | script |
| 2 | DETECT | script |
| 3 | TRIAGE | script |
| 4 | LOCALISE | script |
| 5 | INVESTIGATE | **agent** |
| 5b | JOURNEY RCA | **agent** (escalation) |
| 6 | COMPOSE | **agent** |
| 7 | VERIFY | script |
| 8 | POST + LOG | script |

**1 · PULL** — Queries the analytics REST API with a service account, writes `metrics.json`, appends the day's row to `history.jsonl`. Exactness and repeatability are the only requirements, so no model is involved.

**2 · DETECT** — Compares each metric against two baselines: the same weekday over the trailing four weeks, and the same day-of-month last month. Both matter — this funnel has a weekly rhythm and a billing-cycle rhythm. A flag requires the metric to fall outside both ranges **and** clear a volume floor, so a 10pp move on 30 users cannot raise an alarm.

Absolute thresholds are retained but demoted to a weekly structural review. A rate that has sat above its threshold for a month is a known condition, not news — and a flag that fires every day has stopped being a flag.

**3 · TRIAGE** — Flags are symptoms; **incidents** are what get investigated. Correlated flags are clustered by funnel position and time signature, so one cause cannot spawn four investigations. Each incident is screened against the release log, a holiday calendar, and a partial-data check for late-arriving events. Incidents fully explained by a known cause are annotated and closed without spending an agent.

**4 · LOCALISE** — Sweeps every available breakdown dimension — OS, OS version, app build, partner, tenure, entry surface — and ranks them by how much of the anomaly each concentrates, then **recurses inside the winning segment** until nothing concentrates further. This answers *who* and *all-or-some*: a build where 100% of users fail is a broken build; one where 31% fail is an interaction with something else.

This rung was previously the agent's. Code does it exhaustively and cheaply; the agent did it well on a good day and shallowly on others.

**5 · INVESTIGATE** *(agent)* — Receives a localised anomaly and spends its entire budget on the one question code cannot answer: **why**. Reads error-code semantics and event sequences; returns `{cause, confidence, evidence}`. Read-only. Escalates to 5b on low confidence, a repeat incident, or a human replying `dig` in the thread.

**5b · JOURNEY RCA** *(agent, escalation)* — Code builds two cohorts: users who reached the step before the drop but went no further, and converters from a healthy window. Forward paths for both come from the platform's own flows report — aggregated in-region, nothing exported. The agent reads where the paths diverge: what preceded abandonment, time gaps between steps, retry loops, interleaved errors. Output posts as a thread reply, never in the channel.

**6 · COMPOSE** *(agent)* — Decides what the post should say and in what order, and writes the prose. Emits slot references (`{{funnel.step2.yday}}`), never digits.

**7 · VERIFY** *(script)* — Resolves every slot. Blocks on any unresolved reference, and on any directional claim that contradicts the underlying data.

**8 · POST + LOG** *(script)* — Posts, records the run, collects the team's reactions against each diagnosis.

**Standing** — **HEARTBEAT**: no post by 10:05 raises an alarm on a separate channel; an unattended job that fails silently is worse than no job. **TUNE** *(agent, weekly)*: reads the reaction log and proposes threshold changes as a diff for human approval. It cannot write thresholds.

## The agents

| Role | Decides | Cannot |
|---|---|---|
| **Investigator** | why an incident happened | emit a number · write anywhere · exceed budget |
| **Composer** | what to say, and in what order | emit a number |
| **Tuner** | whether a miss is a bad threshold or a one-off | change a threshold |

## Budgets and stopping

Three caps per investigation, enforced in code: **queries · passes · wall-clock**. The post goes out at 09:50 regardless.

A progress test runs between every pass:

- **Novelty** — the query spec is hashed; a repeat of a query already run this session is refused.
- **Narrowing** — did the pass shrink the affected population or move confidence? If neither, it bought nothing.
- **Two unproductive passes force a pivot**, not a third attempt.

**Pivot ladder** — when a method is exhausted the supervisor moves down it rather than stopping:
`segment sweep → time-shape → sequence comparison → cross-funnel check`.
The last is cheap and worth reaching early: if three funnels moved together, it is not this funnel.

When the ladder runs out, **inconclusive is a valid verdict** and posts with its reasoning:

```
Status: inconclusive — 3 passes, 9 queries, search exhausted
Ruled out: no segment concentration above 40%
           no release in window
           other funnels normal — not platform-wide
Best hypothesis: <stated, low confidence>
To resolve: needs <data this agent cannot reach>
```

The ruled-out list is the valuable part — it is work nobody has to repeat.

**The stop condition lives in the loop, not the prompt.** The agent proposes the next query; a code-side supervisor checks it against novelty, progress and budget, then allows it, forces a pivot, or ends the pass and demands the structured finding. An agent asked to judge whether it is being productive is the worst available judge of that.

Budget is allocated per incident up front — the daily budget split across open incidents with a floor — so the first incident cannot starve the third.

## Output

**Quiet day:** verdict line, snapshot table, nothing else.

**Incident day** adds only what crossed, plus the ladder:

```
INCIDENT — auth-completion failures
  Real?   Yes — above weekday and day-of-month range
  Where?  Eligibility → EMI selected
  Who?    87% concentrated in Android 14.2.x
  All?    No — 31% of that build, all on <partner>
  Why?    Auth timeout. Affected users retried twice then
          abandoned; converters never hit the error.
  Confidence: high · 3 queries · full trace in thread
```

Every rung above **Why?** is produced by code. Sections with nothing to report are omitted, not explained.

## Guardrails

1. **Own credential per service.** No key is reused across services — an agent framework forwards whatever token it is given to whatever host it is pointed at.
2. **Read-only everywhere.** No agent can write to the analytics platform or alter a threshold.
3. **Every number traces to source.** Writers emit slots; code fills them.
4. **Directional claims verified** against the data, or the post is blocked.
5. **Call budget per run and per day.** On breach, degrade to "flagged, not investigated" — never overspend, never fail silently.
6. **Progress enforced in code.** Repeat queries refused; unproductive passes force a pivot; exhausted searches report why.
7. **No retry on schema errors.** Transient failures only; a failing dashboard call is not retried.
8. **Data residency configurable.** When enabled, aggregate queries only — no raw per-user export, no JQL.
9. **Heartbeat.** The pipeline must report its own silence.

## Known pitfalls

Hard-won, and the reason this file exists:

- `math: "sum"` is unsupported for aggregate properties — use `average` and derive (`avg × count` equals the true server-side sum).
- `propertyName`, not `property`. `breakdowns`, not `groupBy`.
- Funnels use `metrics`, not `steps`; `conversionTime`, not `conversionWindow`; and reject a top-level `unit` field entirely.
- `chartType: "table"` collapses all time buckets into one total — use `line` for anything per-day.
- **Eligibility-event split:** the canonical eligibility event exists only from April 2026. Earlier months need a stitched custom event. Runs whose window starts after that date skip the stitch entirely.
- Dashboard calls are not retried. A second attempt on a failing board almost never succeeds and costs a call.
