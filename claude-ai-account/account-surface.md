# claude.ai Account Surface

What was enabled on the claude.ai account, captured 2026-11-09, as a **re-enable checklist**.

**Nothing in this file is exportable.** These are account-side grants and Anthropic-published
packs, not files. This exists so you can rebuild the surface in ten minutes at a new company
instead of rediscovering it by trial.

---

## 1. Skills you created — THE ONLY ONES THAT MATTER

Two, and the source for both is in this repo. Everything else on the account is Anthropic's.

| Web skill | Live source | Status in this repo |
|---|---|---|
| `account-deletion-rca` | `~/.claude/skills/account-deletion-rca/` | De-identified into `skills/generic/funnel-daily-rca/` (qualitative arm) |
| `daily-news` | `~/Documents/Claude/Scheduled/daily-news/` | De-identified into `skills/generic/sector-news-brief/` |

Both originals are company-specific and stay behind. The methods travel.

---

## 2. Anthropic-published skills — reinstate automatically, no action needed

33 enumerated of 34 shown. Delivered as three plugin bundles plus five standalone skills. They
reappear on any account the moment you log in; **do not spend time on these.**

Listed only so you recognise what you had and notice if something is missing later.

**Data bundle** (Oct 2) — the one that did real work:
`analyze` · `build-dashboard` · `create-viz` · `data-context-extractor` · `data-visualization` ·
`explore-data` · `sql-queries` · `statistical-analysis` · `validate-data`

> `data-context-extractor` is the one to run early at a new company — it generates a
> company-specific data-analysis skill by extracting tribal knowledge. It is the fastest
> on-ramp to a new warehouse and pairs directly with `skills/generic/campaign-deep-dive`.

**Remotion bundle** (Sep 29) — video generation:
`remotion-best-practices` · `remotion-captions` · `remotion-create` · `remotion-docs` ·
`remotion-interactivity` · `remotion-maps` · `remotion-markup` · `remotion-multimedia` ·
`remotion-render` · `remotion-saas` · `remotion-studio` · `remotion-upgrade`

**Design bundle** (Sep 23):
`accessibility-review` · `design-critique` · `design-handoff` · `design-system` ·
`research-synthesis` · `user-research` · `ux-copy`

**Standalone:**
`skill-creator` (Oct 28) · `google-workspace` (Oct 14) · `deep-research` (Sep 15) ·
`import-memory` (Sep 15) · `morning` (Sep 15)

> `import-memory` imports a memory export from another AI assistant. Worth knowing about on day
> one if you ever move assistants again.

---

## 3. Plugins (Settings → Plugins → Yours)

Three bundles, all from the Anthropic Directory: **Data**, **Remotion**, **Design**. These are
simply the containers for the skills listed above. Re-enable from the Plugins tab; no config.

---

## 4. Connectors — NOT portable, and mostly company-owned

OAuth grants tied to the account. They cannot be exported, and the work ones die on offboarding by
design. Do not plan around them.

| Connector | Type | Was | At a new company |
|---|---|---|---|
| databricks | Desktop | ✓ connected | 🔴 company — rebuild against their warehouse |
| Metabase (Unofficial, Community) | Desktop | ✓ connected | 🔴 company |
| Mixpanel (web) ×2 | Web | ✓ connected | 🔴 company |
| `mixpanel-user-events` | Desktop | ✓ connected | 🔴 company — **deprecated**, see below |
| Slack | Web | ✓ connected | 🔴 company |
| Atlassian | Web | ✓ connected | 🔴 company |
| Google Drive | Web | ✓ connected | 🟠 personal or work, depending |
| Figma | Web | ✓ connected | 🟠 re-auth if used |
| Apify | Desktop | ✓ connected | 🟢 portable — headless browsing for JS-heavy pages |
| Claude in Chrome | Desktop | ✓ connected | 🟢 portable — drives a logged-in Chrome |
| Control Chrome | Desktop | ✓ connected | 🟢 portable |
| Ahrefs · Asana · Box | Web | not connected | — |

### Rebuild order at a new company

1. **Claude in Chrome / Control Chrome** — no account needed, immediate value.
2. **Apify** — personal account, carries over.
3. **Warehouse connector** (whatever replaces Databricks) — this is the one that unlocks analysis.
   Expect it to be the slowest to get approved; start it on day one.
4. **BI + product analytics** (Metabase/Mixpanel equivalents).
5. **Slack / Atlassian / Drive** — usually SSO, provisioned by IT.

---

## 5. Connector gotchas worth re-reading before you trust a new one

These were learned on specific vendors, but the *shape* of each trap recurs everywhere.

- **Aggregation support is not uniform.** One connector rejected `math: "sum"` entirely; the
  workaround was `"average"` multiplied by the count. Verify your aggregation actually computes
  what you think before you publish a number from it.
- **Parameter names differ from the vendor's own docs.** `propertyName` not `property`;
  `breakdowns` not `groupBy`; funnels needing `metrics` + `conversionTime`. Read the connector's
  schema, not the vendor's API docs.
- **A table chart type can silently collapse time buckets.** If you need per-day rows, request a
  line/series type. A collapsed total that looks like a daily number is a silent, confident error.
- **Data-residency rules remove whole capabilities.** Under India residency there was no JQL and no
  raw export — everything had to go through dashboard/query endpoints. Check residency constraints
  before designing a pipeline that assumes raw export.
- **Scoping errors masquerade as outages.** One tool always errored because it was not scoped on
  that project, not because it was down.
- **Async results need polling.** Warehouse queries returned a `statement_id` rather than a result
  set; assuming a synchronous response silently yields nothing.
- **Prefer the server-side browser for JS-heavy pages**; fall back to driving a real logged-in
  Chrome only when a page needs your session.
- **Deprecated connectors linger in the list and still "work".** The legacy Mixpanel desktop
  connector capped segmentation at ~60 unique values and could not run funnels at all — it
  returned truncated results rather than an error. Check for a newer connector before building on
  whatever is already connected.

---

## 6 · Account ownership

The Claude account is **employer-provided by choice** — see
[`../hermes/credentials-and-env.md`](../hermes/credentials-and-env.md) for the reasoning and the
triggers to switch to a personal one.

Two consequences that matter on arrival:

- **Everything on this page gets rebuilt on the new account.** Skills reinstate automatically;
  connectors need fresh OAuth. Budget an hour in week one.
- **Nothing in the old account comes with you.** Chats and Projects there are company property —
  don't bulk-export them. Your two custom skills are already in this repo, de-identified. That was
  the only portable part.

Keep **GitHub personal**. It holds this repo, which is what actually carries across.
