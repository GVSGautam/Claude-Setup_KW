---
name: sector-news-brief
description: "Use when setting up a sector news brief. Dedupe, ship."
---

# Sector News Brief

Stand up an unattended, recurring news-and-regulatory briefing for a company operating in any
sector — not just fintech. This skill is the distilled operating playbook from ~520 automated runs
of three sibling briefings (full morning, evening catch-up, product-focused) at a fintech company.
The mechanics below are battle-tested; only the sector, company, competitors and regulators are
parameters you supply.

## Instantiating for a new sector — checklist

Before scheduling anything, fill in these parameters (keep them in one place — a state file or the
top of the scheduled prompt — so every run reads the same values):

1. **Company** — the business the briefing serves, and its one-line position in the sector.
2. **Sector regulator(s)** — the body/bodies that issue binding rules for this sector (e.g. a
   banking regulator, a health regulator, an energy regulator, a telecom regulator). List each
   regulator's notifications/circulars page and enforcement-actions/press-release page by URL.
3. **Direct partners to flag by name** — any party whose regulatory trouble is *your* trouble (an
   issuing bank, a manufacturing partner, a platform you depend on). Flag enforcement action on
   these above all else.
4. **Competitor watchlist, tiered by category** — group competitors by sub-segment (the fintech
   original split payments / BNPL / lending / neobank / wealthtech / insurtech / crypto — your
   sector has its own natural segments). A flat list degrades over time; a tiered one stays legible.
5. **Source list, tiered** — see "Source-selection strategy" below. Build it, don't borrow someone
   else's company-specific list wholesale.
6. **Delivery destination** — chat channel, email, doc — and whether morning/evening/product
   splits make sense for this audience (see "Scheduling and the morning/evening split").
7. **Signal bar** — what counts as worth including vs. noise for *this* business (see "Relevance
   filtering"). Write explicit include/exclude lists; don't leave it to judgment call each run.
8. **Length budget per edition** — a hard character cap, enforced every run.

Everything past this point explains *why* each of these choices matters and how to execute them.

---

## Source-selection strategy

Build the source list in three tiers, and treat it as a living asset, not a one-time list:

1. **Primary/regulatory sources — mandatory, checked every single run, never skipped.** These are
   where the regulator's own enforcement actions and rule changes land first, often a day or two
   before trade press picks them up. For each regulator, track two pages: a *notifications/rulings*
   page and a *press-releases/enforcement* page. Scan the notifications page for anything dated
   today or yesterday; scan the enforcement page across the last **48 hours**, not just today —
   regulators often publish before media coverage catches up, and a single-day scan misses items
   that appeared the day before and are still new to your readers.
2. **Direct partner enforcement — mandatory, named-entity scan.** Beyond the regulator's own
   pages, specifically watch for enforcement language ("monetary penalty", "licence cancelled",
   "directions under [statute]", "business restrictions", "corrective action") naming your direct
   partners. Anything on your single most load-bearing partner (the one whose outage or penalty is
   an existential risk to you) is flagged regardless of penalty size; action on secondary partners
   still belongs in the brief.
3. **Aggregator/trade press — tiered, pruned on failure.** A fixed list of trade publications and
   wire services covering the sector. Don't rely on the fixed list alone — run 3-5 broad searches
   every full-edition run using watchlist company names plus the current month/year, specifically
   to catch stories the fixed list would miss. This broad-search step is a deliberate widening,
   not a fallback to use only when the fixed list comes up empty.

**Keep the source list current, every run, not as a one-off setup task:**
- *Discover*: if a broad search turns up a new outlet that produced a genuinely relevant, accurate
  story not in the fixed list, add its URL for next time.
- *Prune*: if a fixed-list source fails to load via every available fetch route for 3 consecutive
  runs, drop it — log the drop with the date of the 3rd failure.
- *Persist*: when the list changes, write the change back into the scheduled task's own prompt/state
  (not just a one-off mention), and propagate the identical change to every sibling edition that is
  meant to share the same source list (see scheduling section) — otherwise editions silently drift
  apart over months of unattended runs.
- *Log*: append one line to a changelog recording what changed and why.

**Pull two distinct kinds of item out of every source, not just one:** items tied to a *named
competitor* (launch, partnership, funding, leadership change, outage), and items about the
*sector/ecosystem in general* that don't name any single company (rate-setting decisions, volume or
adoption trend data, systemic risk indicators, sector-wide surveys). It's tempting to scan only for
named-competitor hits; the ecosystem-level items are exactly the context a trade-press-only scan
misses, and readers rely on this brief for both.

## Failure modes to design around

- **JS-rendered pages that return empty text** via a plain browser-text-extraction tool (common on
  regulator sites) — a headless-browser-with-rendering fetch route usually succeeds where simple
  text extraction doesn't. Don't drop a source after one failed route; try at least two independent
  fetch mechanisms per URL before giving up on it for that run.
- **A fetch connector that degrades silently** — e.g. a browser-automation tool whose page-read
  step starts failing even though its tab-open/list-tabs calls still succeed. Recognize this as a
  connector-level failure (affecting every page) rather than a page-specific one, and fall through
  to the next route faster instead of burning retries on a dead connector.
- **Paywalls and stale/cached feeds** — treat a source timing out or erroring as *unknown coverage*
  for that run, not as "no news" — note it internally rather than silently treating the gap as a
  clean scan.
- **Total source failure** — if every fetch route and every broad search fails and you have zero
  real content, do not post a brief. Silence is correct; a brief built on nothing is worse than none.

## Deduplication — across sources, and across editions

Two different dedup problems, both real:

1. **Across sources in the same run** — the same underlying event (a product launch, an
   enforcement action) will show up rewritten across multiple trade outlets. Collapse these into one
   item; don't report the same event three times because three outlets covered it.
2. **Across editions** — if you run more than one edition per day (e.g. a morning full briefing and
   an evening catch-up), the evening edition must only cover what's genuinely new *since* the
   morning one, not re-report the same ground. Before gathering new content, read back the last 1-2
   messages/posts from the delivery destination to see what was already said, and treat that as the
   cutoff. A product-focused companion edition covering the same destination audience needs the
   same check in reverse — read what the general brief already posted that day and explicitly skip
   those stories, prioritising instead the angles the general brief doesn't cover (e.g. global vs.
   local, or product-strategy vs. regulatory).

## Relevance filtering — the signal bar

Write an explicit, ordered priority list and an explicit never-include list; don't leave this to
per-run judgment, because judgment drifts across hundreds of unattended runs. A priority order that
held up well in production, adaptable to any sector:

1. Regulatory enforcement on your single most load-bearing partner — top priority, always included.
2. New regulator rules/directions that affect your core product or operations.
3. Competitor product/feature/UX changes.
4. Competitor partnerships, integrations, distribution deals.
5. Infrastructure or platform changes at competitors.
6. New verticals, market entry, licence changes.
7. Leadership or org changes at competitors.
8. Major outages or service incidents.
9. Acquisitions — only if strategically significant to your segment.
10. Funding rounds — only if size or investor identity signals a strategic shift into your segment,
    or signals distress.
11. Macro/ecosystem trend data relevant to your segment (rate/cost trends, adoption or volume
    trends, systemic risk trends, forecast revisions) — include even when no single company is
    named; this is context, not noise.

**Never include, regardless of sector:** bare stock-price movements or intraday market-cap moves;
IPO price bands, listing prices, grey-market premiums, post-listing stock performance; quarterly
earnings or revenue figures unless they reveal a clear strategic threat or pivot; anything purely
financial with no product, competitive, regulatory, or trend angle attached.

## Scheduling and delivery mechanics

A single daily firing is often not enough and a single giant brief is often too much. The pattern
that worked:

- **Morning / full edition** — covers everything from the last 24 hours (regulatory, competitor,
  ecosystem-trend). This is the canonical daily record; the heavier, longer edition.
- **Evening / catch-up edition** — covers *only* what happened since the morning edition fired
  (typically "since noon"). Shorter, narrower, explicitly scoped to avoid re-reporting the morning's
  ground (see dedup above). If nothing genuinely new has happened, skip posting entirely rather than
  padding out a near-empty update.
- **Product/strategy companion edition (optional)** — if there's a second audience (e.g. a product
  team) that wants a different lens on the same news cycle, run a separate edition that explicitly
  reads what the general brief already posted and deliberately covers the complementary angle
  (e.g. global developments vs. local, or product-strategy vs. compliance) instead of duplicating.
- If the scheduler only supports one fire-time per task, each edition is a separate scheduled job.
  Keep their shared source lists, routing, and formats in sync deliberately (a sync note at the top
  of each file, cross-referencing the others, plus propagating any source-list change to every
  sibling job) — this is the practical substitute for a true single shared config.
- **Stagger the fire times off the hour** (e.g. 12:08 and 17:41 rather than 12:00 and 17:30). Round
  times collide with every other scheduled job on the machine and with the source sites' own
  publishing cron, which is exactly when fetches are slowest and most likely to fail.

## Output format and length discipline

- Bullet every discrete item with a leading dash; never run items together in dense prose — this is
  read in seconds, not studied.
- Use clear section headers per category (regulatory, ecosystem trend, competitor moves, internal
  alerts) and omit any section with nothing to report that run — don't force an empty section into
  the output.
- Every item should connect to a concrete business implication, not just restate the headline: say
  what the business should do or know, and by when, for regulatory items; say why it matters for
  this business specifically, for competitor items; connect the data point to a concrete planning
  implication (cost, demand, risk appetite, competitive dynamics), for trend items.
- Don't include a "sources checked" section in the delivered message — that's internal bookkeeping
  for source-list maintenance, not something the reader needs every time.
- Enforce a hard character cap per edition (the full edition can run longer than the catch-up
  edition) and hold to it every run — length creep is a slow failure mode across hundreds of runs.
- If an automation leaves browser tabs or sessions open, close them every run as the last step,
  regardless of whether anything was posted — don't let cleanup depend on the happy path.

### Chat-platform rendering quirks

These cost several runs each to discover, and none of them are in any platform's documentation:

- **Consecutive newlines get collapsed.** Paragraphs that look spaced in your draft arrive as one
  dense block. Put a blank Braille character (`U+2800`) on its own line between paragraphs to force
  a visible gap — it is whitespace to a reader and a real character to the renderer.
- **Markdown horizontal rules (`---`) can be rejected outright** by the posting API. Use a bold
  header or a blank line as a separator instead.
- **Bold the headline of every item.** Without it, consecutive items visually merge and the reader
  cannot tell where one story ends and the next begins.
- **Respect the per-message character cap** (3000 on one widely used platform). Above it, split
  into two posts and broadcast the continuation back to the channel — otherwise half the brief is
  buried in a thread nobody opens.
- **Resist an editorial "our take" section** when the audience is a team of people paid to form
  their own view. Report the news; let them draw the conclusion. It also stops the brief from
  slowly becoming an opinion column nobody trusts.

---

## Worked example — India consumer-fintech instantiation (illustrative only)

This is how the parameters above were filled in for one real instantiation; it is an EXAMPLE, not a
template to reuse verbatim for a different company or sector.

- **Company**: a credit-card/NBFC fintech issuer in India.
- **Sector regulator(s)**: Reserve Bank of India (RBI) — notifications page and press-releases page,
  scanned for prudential norms, credit-card/NBFC directions, and monetary-policy statements; National
  Payments Corporation of India (NPCI) — UPI circulars page, scanned for new circular numbers.
- **Direct partners to flag by name**: the card-issuing bank partner (highest priority — any RBI
  enforcement action against it is flagged regardless of size), plus several other partner/benchmark
  banks whose RBI enforcement actions were also tracked as a secondary tier.
- **Competitor watchlist, tiered**: digital payments players, credit-card/BNPL players, lending-tech
  players, neobanks, wealthtech players, insurtech players, a crypto exchange — each its own tier
  rather than one flat list.
- **Source list, tiered**: the two regulator pages (mandatory every run); a fixed list of ~9 Indian
  business/fintech trade outlets, each tried via a headless-render fetch first and a plain browser
  second, pruned after 3 consecutive total failures; plus 3-5 broad web searches per full edition
  using watchlist names and "[regulator] + [month/year]" as query seeds.
- **Delivery destination**: a team chat channel, two editions a day (morning full briefing around
  midday local time, evening catch-up in late afternoon), plus a separate product-team companion
  edition at midday that explicitly excluded anything already posted to the general channel and
  instead prioritised global fintech/product-strategy stories over local regulatory ones.
- **Signal bar**: the priority order and never-include list above, applied verbatim.
- **Length budget**: full edition under 4000 characters, evening catch-up under 2000, product
  edition under 3000 (split into two posts above that).

