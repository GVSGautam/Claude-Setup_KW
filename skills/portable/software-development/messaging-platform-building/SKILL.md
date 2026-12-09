---
name: messaging-platform-building
description: Use when building template managers for messaging platforms.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [messaging, compliance, vendor-abstraction, template-management, rule-engine, webhooks, failover]
    related_skills: [test-driven-development, spike]
---

# Messaging Platform Building

Use when designing and building a communication platform for a business — anything that manages templates, compliance rules, vendor APIs (WhatsApp, SMS, email), and failover. This covers the architecture, design patterns, compliance engines, and testing workflow.

## When to Use

- Building a WhatsApp/SMS/email template manager that talks to vendors (Karix, Twilio, AWS SES)
- Adding compliance checking, category management, or approval workflows to existing comms
- Designing multi-language template variants with health/failover logic
- Reverse-engineering an existing comms platform to understand its design before building your own

## Design Principles

### 1. Vendor Abstraction from Day One

Never hardcode vendor-specific logic into your business rules. The rule engine should not know if it's talking to Karix, Twilio, or mock data.

**Pattern:**
```
Business Logic (checker, groups, failover)
        ↓
Vendor Adapter Interface (send, status, approve)
        ↓
Specific Vendor (Karix, Twilio, mock)
```

**Why this matters:** The day you need to switch vendors (or add a second one for testing), you delete/replace one file, not rewrite the whole system.

**Implementation:** Define a vendor interface (trait/protocol/interface depending on language) with methods for the operations you need:
- `getTemplateStatus(id)`
- `checkApproval(id)`
- `sendMessage(template)`
- `updateTemplate(id, content)`

Create implementations:
- A real one pointing at the actual BSP's API
- A mock returning canned responses (for testing, development, demos)
- A noop (for read-only scenarios)

Build and test against mock first. Real vendor adapter can land later or even during development.

### 2. Separate Structural Rules from Risk Scoring

Structural rules reject templates — they are binary (pass/fail). Risk scores categorize templates on a 0–100 scale. They must be in different modules.

**Structural checks (errors):**
- Variable count matches placeholders
- Required fields present
- Length within carrier limits
- Format valid (JSON, HTML, etc.)

**Risk checks (scoring):**
- Marketing keywords → higher score
- Promo codes/discounts → higher score
- Actionable buttons → score adjustment
- Language-specific penalties

**Why split:** Structural errors block submission. Risk scores are thresholds, not absolutes. When Meta changes what it categorizes as "Marketing," you change one scoring weight, not validation logic.

**Pitfall:** Hardcoding category thresholds as `if score > 50` in business logic. Store thresholds in a table so the user can tune them without a deploy.

### 3. Multi-Language Support from the Start

Don't add language as an afterthought. Every template rule, every score, every check runs per language.

**Data model:**
```
Template (group_id, name)
├── Variant (language)
│   ├── content
│   ├── variables
│   └── checks { structural, risk_score, suggestions }
```

**Why:** A template passes in English but fails in Hindi because Hindi vowel clusters break the character counter. A single "live template" per group means failing over correctly when one language is pending approval.

**Pitfall:** Treating language as a tag on the template instead of a first-class entity. Language changes the entire structural model — length, character sets, even what variables are valid.

### 4. Health Status = Derived, Not Stored

Don't store `status: 'at_risk'` in the database. Derive it from facts:
- Is any variant pending approval?
- Do backups exist and are they healthy?
- Has an alert been raised in the last N days?

**Pattern:**
```python
def get_template_health(template_id):
    variants = db.get(template_id).variants
    backups = db.backups_for(template_id)
    alerts = db.alerts_for(template_id, days=7)
    
    if any(v.approval == 'pending' for v in variants):
        return 'at_risk'
    if not backups or all(b.broken() for b in backups):
        return 'at_risk'
    if alerts and any(a.severity == 'high' for a in alerts):
        return 'at_risk'
    return 'healthy'
```

**Why:** Derived status is always correct. Stored status gets out of sync with reality. When the database is the source of truth, queries become buggy — users rely on stale snapshots.

**Pitfall:** Store health as an event log instead ("status_changed: pending → at_risk"), then query it at runtime. The log is an audit trail; the derived value is the system state.

### 5. Webhook → Event → Alert → Action (not Webhook → Immediate Action)

When a vendor sends a webhook (approval status changed, delivery failed), insert an event into a queue. Dedup at the database level, process events, raise alerts, then trigger actions.

**Pattern:**
```
Webhook /api/webhooks/[vendor]
    ↓ (parse + dedup at the database)
Event Store
    ↓ (async worker or cron)
Event Processor
    ↓ (raises alerts, decides failover)
Alert Queue
    ↓ (async dispatch)
Action Executor (send notification, failover, retry)
```

**Why:** Deduplication at the database (unique constraint on `(webhook_id, timestamp)`) means retried webhooks don't trigger duplicate failovers. The event log is immutable so you can replay from a point if processing breaks.

**Pitfall:** Processing webhooks directly. Duplicate webhooks (vendor retries, network hiccups) trigger multiple failovers. The same backup gets selected twice, consuming quota.

**Mitigation:** Dedup via `ON CONFLICT DO NOTHING` (Postgres) or similar at insert time. Store `webhook_delivered_id` to detect retries.

### 6. Failover Selection = Deterministic Scoring, not Ad-Hoc

When the live template fails approval, don't manually pick a backup. Score all backups on the same rubric as the live one, pick the healthiest.

**Why:** Manual picks are unmaintainable — which backups are good? By what criteria? Scoring means the user defines the criteria once, and failover uses them automatically.

**Pitfall:** Failover logic in the webhook handler ("if status=REJECTED, use backup_v2"). When you add a third backup or change scoring, you're editing production webhook code.

**Better:** Store `preferred_backups: [v2, v1]` in the group, keyed by language. On failover, iterate the list, run the checker on each, pick the first scoring below the threshold.

### 7. Cost Model as a First-Class Query

Make it easy to ask: "What is a category change worth in rupees per month?"

**Pattern:**
```python
def cost_of_category_change(group_id, old_cat, new_cat):
    volume = db.message_volume(group_id)  # /month
    old_rate = pricing[old_cat]
    new_rate = pricing[new_cat]
    return (new_rate - old_rate) * volume
```

Make `pricing` and `message_volume` queryable by the user, not hardcoded.

**Why:** When Meta's pricing changes or the user's volume scales, you can run this query and answer "does failover to this category cost us more?" Business ops uses this to decide thresholds.

## Testing Strategy

Use TDD and test the pure logic first (rule engine, scoring, failover selection) before touching webhooks or vendor APIs.

### Layers (bottom to top)

1. **Rules Engine (pure functions)** — test with unit tests, no database
2. **Groups & Variants** — test with an in-memory SQLite, no vendor API
3. **Health & Failover** — test with mock vendor, in-memory DB
4. **Webhook Handler** — integration test with mock vendor + real event processing
5. **End-to-End** — webhook → failover in a running server

### Unit Test Pyramid

- **Bottom (many):** `test_checker_scores_abandoned_cart_95()` — one template, one assertion
- **Middle (fewer):** `test_failover_selects_healthiest_backup()` — multiple components, mock vendor
- **Top (rare):** `test_webhook_triggers_failover_end_to_end()` — running server, real network

### Quick Reality Check

Begun writing a checker? Run the first test against a real template + real Meta scoring rules **before** shipping any code.

**Pitfall:** Building a scoring engine on assumptions about weights. First test run against a template with explicit discount + promo code will fail and teach you the weights are wrong. Good — you discovered this in a test, not in production.

**Workflow:** Score a few known templates (abandoned cart, promotional, marketing, transactional) manually using Meta's docs. Then write tests that must produce those scores. Watch tests fail. Tune weights. Watch tests pass.

## Project Structure

```
src/
├── lib/
│   ├── templates/
│   │   ├── checker.ts      (structural + risk scoring)
│   │   ├── lint.ts         (validation logic)
│   │   └── types.ts        (template, variant, alert types)
│   ├── groups/
│   │   ├── backups.ts      (backup set rules, compatibility)
│   │   ├── health.ts       (derived health status)
│   │   └── failover.ts     (failover selection logic)
│   ├── alerts/
│   │   ├── kinds.ts        (alert type definitions)
│   │   └── format.ts       (alert rendering for UI/email)
│   ├── vendors/
│   │   ├── interface.ts    (the trait all BSPs must implement)
│   │   ├── mock.ts         (mock implementation)
│   │   └── karix.ts        (real Karix adapter)
│   └── cost/
│       └── model.ts        (pricing, volume, ROI queries)
├── db/
│   ├── schema.ts           (types for all tables)
│   └── migrations/         (numbered, applied in order)
├── api/
│   ├── routes/
│   │   ├── lint.ts         (POST /api/lint, the core checker)
│   │   ├── webhooks.ts     (POST /api/webhooks/:vendor)
│   │   └── resolver.ts     (GET /api/v1/groups/:key/active)
│   └── middleware/         (auth, logging, error handling)
├── pages/
│   ├── templates/          (UI for editing templates)
│   └── alerts/             (UI for viewing alerts + failovers)
and
└── tests/
    ├── checker.test.ts     (all scoring tests)
    ├── failover.test.ts    (failover selection)
    └── webhook.test.ts     (webhook → failover)
```

## Key Pitfalls

### Pitfall 1: Category Weights Are Guesses

**Problem:** You assign "marketing" keyword → +35 points without data. First test runs, fails.

**Fix:** Use Meta's published categorization docs as a starting point. Test against templates you know the category of. Iterate weights based on test results, not intuition.

**Prevention:** First test run is against real Meta rules. Watch it fail. The failure teaches you the weights are wrong. Good — that's the point of TDD.

### Pitfall 2: Webhook Deduplication Happens Too Late

**Problem:** Vendor retries a webhook. Your handler runs twice. Failover triggers twice. You send two messages on two different templates.

**Fix:** Dedup at the database — `INSERT ... ON CONFLICT DO NOTHING` with a unique key `(vendor_webhook_id)`. The second webhook hits the unique constraint and is dropped at insert time, never reaching the handler.

**Prevention:** Webhook handler is dumb — it just processes events that made it into the database. The database deduped them. If you're hand-checking for duplicates in code, you're doing it wrong.

### Pitfall 3: Failover Stored as Static Rules

**Problem:** Hardcode failover as `if status=REJECTED then use backup_v2`. Add backup_v3 later. Code change.

**Fix:** Store `preferred_backups` as a list in the template group. Failover reads the list at runtime.

**Prevention:** Failover is data, not logic. If it's in an if-statement, move it to a table.

### Pitfall 4: Separating Multi-Language Too Late

**Problem:** Built a single-language checker. Now adding Hindi. The checker assumes Latin character sets. Everything breaks.

**Fix:** From the beginning, the checker runs per-language. A template has one live variant per language, one set of backups per language. Health is per-language.

**Prevention:** Data model must reflect this from day one. Even if you launch with one language, the schema must support variants.

### Pitfall 5: Health Status Stored Instead of Derived

**Problem:** Store `status: 'at_risk'` in the template. When a backup is added, status doesn't update. User adds backup_v2, still sees "at_risk".

**Fix:** Derive status from facts: approval pending? Backups broken? Recent alerts? Compute it on every query.

**Prevention:** Think of the database as an event log, not state. Queries compute state from the log.

### Pitfall 6: Assuming Approval Endpoints Match Across Vendors

**Problem:** Karix approval status is `APPROVED | PENDING | REJECTED`. Another vendor is `ACTIVE | REVIEW | DENIED`. Code assumes they're the same.

**Fix:** Vendor adapter normalizes to canonical types: `Approved | Pending | Rejected`. Each adapter maps its vendor's response to canonical.

**Prevention:** Vendor interface defines the canonical types. Adapters implement the mapping. Business logic never sees vendor-specific values.

## Gotchas

### Auth & Sessions

The checker is stateless and can be called from anywhere (webhook, frontend, cron). Don't require a session. For the dashboard (UI), add auth as a middleware, not in the checker.

### Scheduled Sync

If you poll vendor APIs for status changes (instead of relying on webhooks alone), use a cron job that:
1. Runs every N minutes
2. Fetches status of all templates from the vendor
3. Compares to cached status in your database
4. Inserts events for status changes
5. Processes events (same as webhook handler)

Duplicate webhooks + duplicate cron jobs = safe (dedup at database). Missing webhook = cron catches it next run.

### Live Templates Across Regions

If you support multiple regions (India, US, SE Asia), each might have different category rules or approval processes. Store rules per region, not globally.

## Implementation Checklist

- [ ] Vendor interface defined; mock and noop implementations work
- [ ] Checker runs and produces 0–100 scores
- [ ] Weights validated against 3–5 real templates + known categories
- [ ] Multi-language checker works (test with EN + one other language)
- [ ] Groups & backups: can create, list, update preferred backups
- [ ] Health derived from approval status + backup health + recent alerts
- [ ] Failover selection: scores all backups, picks first below threshold
- [ ] Webhook dedup proven (send same webhook twice, only one event inserted)
- [ ] Webhook → event → failover: end-to-end test passes
- [ ] Cost model queries: can compute cost of a category change
- [ ] API: resolver returns active template + its category for a group
- [ ] All logic tests green, end-to-end test green
- [ ] Fresh clone of repo can run all tests without credentials
