---
name: personal-spends-tracker
title: Personal Spends Tracker
description: 'Use when building a finance tracker with PDF imports.'
version: '1.0'
author: hermes
license: MIT
keywords: ['finance', 'dashboard', 'spends', 'budget', 'deduplication', 'categorisation', 'recurring']
tags: ['data', 'dashboard', 'offline']
hermes:
  tags: [personal, data]
  related_skills: [data-analysis-reporting, xlsx]
---

# Personal Spends Tracker

## When to Use

Use when building a personal spends tracker: PDF statement ingestion, deduplication, rule-based merchant categorisation, recurring transaction detection, and dashboard generation. Designed for self-contained offline operation with no external APIs.

A spends tracker that works offline and without external services. Single source of truth is a JSON store of transactions; every other file (dashboard, CSVs, reports) is rebuilt from it on demand. Rules are config-based regex, not LLM guessing.

## Architecture

```
statements (PDF / email / SMS)
      ↓ [import_pdf.py / import_email.py / import_sms.py]
      ↓
data/transactions.json          source of truth, append-only with dedupe
      ↓ [build.py]
      ↓ (enrich: transfer detection, categorisation, recurring detection)
      ↓
dashboard/data.js (+ .csv, .csv for review queue)
      ↓
dashboard/index.html            static file, zero-server, open from disk
```

Each transaction has an immutable `txn_id` (hash of account + date + amount + narration) that persists even if category or recurring status changes. Re-importing an overlapping statement is a no-op. Recategorising retroactively fixes history because `build.py` re-enriches the whole store every run.

## Core Rules

**For merchant extraction by narration grammar (UPI, IMPS, card formats, NEFT, CRED, CheQ), see `references/indian-bank-narration-formats.md`.**

**Amount is always positive; direction (debit/credit) carries sign.** Prevents sign-flip bugs when amounts flow through aggregations.

**Dedupe is by `txn_id`, which excludes category.** When you recategorise a transaction, its identity does not change. This is why you can safely edit config files and rerun `build.py` — all old categorisations are forgotten and reapplied.

**Rules, not LLM.** Categorisation uses config/categories.json (merchant regex → category). Recurring detection matches config/recurring.json (expected amounts, accounts, patterns). Both run offline, cost nothing, and give the same answer every time.

## The Two Silent Killers

These are the mistakes a naive tracker makes and reveals months later:

### 1. Double Counting (Transfers)

A credit card transaction appears twice: once on the card statement, once as a bill-payment *debit* on your savings account. If you don't exclude the second, every month is inflated by roughly your card spend. **Additionally**, internal transfers between your own accounts (HDFC → SBI, checking → savings) can be counted as spend unless detected.

**Detection uses two methods:**

1. **Structural pairing:** A debit on one account and a credit on another with the same UPI/IMPS reference number and amount are paired and both marked `category: "Transfer"`, excluded from spend. This requires **both statement imports**; an unpaired leg (e.g., a transfer to an account whose statement is not yet imported) stays visible as spend — the conservative choice.

2. **Regex patterns (legacy):** In `config/accounts.json`, patterns like `"payment.*due"` or `"card.*bill"` match bill-payment narrations on savings accounts and mark them as transfers. **Deprecated for name-based patterns** — a pattern matching your own surname (`"{{YOUR_NAME}}"`) cannot distinguish a transfer to your own SBI account from a payment to a relative with the same surname, and it hides legitimate spend.

**The dashboard shows the excluded total** so you can eyeball whether detection is catching the right things.

**Pitfall (critical):** Never add a name-based transfer rule. A transfer to your own SBI account from HDFC and a payment to a family member look identical in the narration and both match your name. Structural pairing by IMPS/UPI reference is accurate; name rules are not. If a transfer to your own account stays visible as spend because you have not imported that account's statement, that is correct conservative behaviour — import the statement to pair and exclude it.

**Pitfall (amount-matching transfers):** An amount-matching fallback rule (`same amount, opposite direction, <2 days`) is useful but dangerous when combined with merchant-name matching. A debit on HDFC with narration "KHAZANA GOLD" matching amount ₹10,000 can be paired with an unrelated credit from a different merchant at the same amount on the same day. Use amount-matching only as a second pass after reference-number pairing. When a merchant pattern explicitly names the source (e.g., "khazana"), exempt debits that match the named merchant pattern from amount-matching — the merchant is proof of identity, and an equal amount is a coincidence waiting to happen.

### 2. Silent Miscategorisation

An unknown merchant stays `Uncategorized` rather than being guessed. The dashboard banners uncategorised spend as a percentage and fails if it exceeds a threshold (default 5%, configurable). The review-queue CSV ranks unknowns by size (largest first) so you tag the ten that matter, not three hundred that don't.

**Pitfall:** If you ignore the review queue, the same merchants appear under `Uncategorized` every month, making the category split useless. Spend 5 min adding ten regex rules and the coverage jumps to 90%. Do this when you add a new credit card — do not punt until December.

## Phases and Ingestion

**Funding transfers are invisible until both accounts are imported.** If you have a home loan debited inside SBI savings (\u20b935k monthly) but SBI was not yet imported, the HDFC→SBI transfer (\u20b930–40k monthly) appeared as legitimate spend on HDFC, distorting your category split. Once you import SBI savings, the transfers pair by IMPS/UPI reference and both are excluded, and the real loan EMI becomes visible. Import savings statements for **any account that funds loans, EMIs, or major bill payments** alongside the account receiving the funds.

Drop PDFs into `data/raw/`, named so each filename contains an account id:

```
hdfc_diners_2026-10.pdf
ice_savings_2026-09.pdf
sbi_aurum_2026-11.pdf
```

Account ids are defined in `config/accounts.json`. Password-protected PDFs are supported: fill in `secrets/pdf-passwords.json` (gitignored, never committed).

Run:

```bash
python3 src/import_pdf.py --dry-run data/raw/*.pdf    # inspect first
python3 src/import_pdf.py data/raw/*.pdf              # import
python3 src/build.py && open dashboard/index.html
```

The generic PDF parser works for most Indian bank statements (uses `pdftotext -layout` and regex on the text). Each issuer formats differently; on first import a parser might reject rows that don't match the expected layout. The tool reports these in the console and saves raw text to `data/text/` for auditing. If >10% are rejected on a new issuer, you need a dedicated parser — tell the tracker owner.

**Importers available:**
- **sbi_card**: Credit card transactions (tabular summary box).
- **sbi_savings**: Savings account statements (transaction type marker above row, running balance column). Reconciles against balance chain, not summary box.
- **icici_savings**, **hdfc_savings**, **axis_savings**, **yes_savings**: Generic savings account parser (tabular with balance column).
- **scapia_federal**: Credit card transactions (date · HH:MM merchant Rs amount format; refunds marked with tags).
- **Credit card parsers**: HDFC Diners, ICICI Sapphiro, Yes RuPay, Flipkart Axis, SBI Aurum. Each has its own layout; parser auto-detects by account ID in the filename.

**Pitfall:** `pdftotext -layout` preserves the visual column structure. If a statement is scanned (not PDF-native text), `pdftotext` returns nothing. Check `data/text/<statement>.txt`; if it is <200 chars, the PDF is a scan — it needs OCR (not yet in the tool). Re-export the statement as a properly-extracted PDF from the bank website if possible.

**Balance reconciliation:** Most savings/checking statements have a summary box ("closing balance"). The parser reconciles this against the last row's running balance. **SBI statements have no summary box** — instead, the header prints "Clear Balance" (today's balance, not period-end). The parser verifies the balance chain row-by-row instead. When an archived year statement shows a balance mismatch, this is expected: the "Clear Balance" is from today, not the statement period. **Pitfall:** If a statement is printed months later and you are reading a year-old SBI savings printout, the "Clear Balance" will be months ahead of the statement period; this does not indicate an error in the historical data.

### Phase 2: Email Statements (IMAP)

Not yet built. Planned: `src/import_email.py` polls Gmail (or other IMAP) via an App Password stored in `secrets/email.json`, pulls statement attachments, and feeds the same store. An App Password is deliberate: it does not expire and needs no Google Cloud project, so nothing breaks when a token cycles.

### Phase 2b: Credit Card Facts (limits, points, benefits)

After you import statements, run:
```bash
python3 src/cards.py
```

This reads the PDFs and writes `data/card-facts.json`: credit limits, available limits, closing point balances, and statement dates. These are facts extracted directly from the statements, never guessed.

The dashboard shows these facts alongside gaps. Limits and points appear because statements printed them; milestones and point valuations show a gaps section instead of a guess. See `references/credit-card-facts-and-benefits.md` for what each issuer prints, and `config/cards.json` for how to add unconfirmed benefit rules.

**Pitfall — published benefit tables describe fee-paying variants.** Nil-fee cards have different milestones and earn rates. Do not assume; verify against your T&C before displaying a threshold that influences spending decisions.

### Phase 2c: Self-Contained Shareable File

Every build also writes `dashboard/spends-dashboard.html` — a single file that inlines all data and runs entirely offline. This is for sharing with someone you trust (wife, family) or viewing on another device without a server.

**Why a separate file:** The main `index.html` loads `data.js` via `<script src>`, which browsers block over `file://` on a phone or another machine. The page opens and shows nothing. Inlining removes the fetch entirely, so one file works anywhere with no server and no sibling files. Verified by opening the HTML alone in an empty directory.

**Gitignored deliberately:** This file inlines every narration, counterparty name, and UPI handle, so it is something to hand to a person directly, never to commit or upload somewhere that generates a link.

**Carries a snapshot timestamp** in the banner, because a shared copy has no way to tell the reader it has gone stale. A month-old threshold read as current is worse than no dashboard.

Use it for:
- **Sharing with your wife:** AirDrop, WhatsApp (as document), or email. One file, opens in any browser, works offline.
- **Viewing on your phone:** Download from Google Drive or email, open with Chrome. Mobile layout (slide-over menu, sideways-scrolling tables) works on 390px screens.
- **Family members abroad:** Email one snapshot file. No URL, no server, no ongoing access, just a single point-in-time view.

### Phase 3: SMS Alerts (Scheduled Backup from Phone)

Not yet built. Planned: `src/import_sms.py`. Phone backs up bank SMS daily to its local storage, then Google Drive (or a label on `{{YOUR_NAME}}@gmail.com`); Mac polls the newest backup periodically and imports.

**Architecture (decided 2026-11-15):** Scheduled full backup, not per-message forwarding. Why:
- **Idempotent.** Each backup is complete, so missed or duplicate runs change nothing. A week offline, next backup still has those messages.
- **Verbatim XML.** Per-message forwarders reformat and truncate; a backup exports message bodies as-is.
- **No custom app needed.** Building a purpose-built SMS forwarder requires sideloading (Google restricts SMS permissions to the device's default SMS handler on Play Store) and re-signing when you rebuild it — a machine tax to replicate existing apps.

**Phone side:** Install SMS Backup & Restore (SyncTech, `com.riteshsahu.SMSBackupRestore`). Select **bank conversations only** (HDFCBK, SBICRD, ICICIB, etc.) to keep personal messages out of the export. Schedule daily backup to local storage, then upload to Google Drive or USB. See `references/sms-phone-setup.md` for step-by-step phone setup on Samsung S22 Ultra. This app is trusted (read access only, used by millions for backup before switching phones), not a purpose-built custom forwarder (which would require sideloading and re-signing when rebuilt — a machine tax for no gain).

**Parsing:** Per-issuer regex patterns extract amount, merchant, direction from each SMS body. Bank SMS is mostly non-spend (OTPs, balances, promos, failed-payment notices); parsing requires **explicit debit phrasing per issuer**, not just any rupee figure.

**SMS rows are provisional, not facts.** An alert SMS and the statement row weeks later are the *same transaction*. Importing both double-counts every card charge. So SMS rows get tagged `provisional: true` and `source: "sms"`, and when a statement for an account/window is imported, the statement rows **supersede** the entire provisional window for that account, deleting the SMS rows first. Never merge or pair on amount + date — a day with two equal charges will mispair. The provisional status protects this: provisional rows are disposable, and the whole guarantee rests on them never being edited into permanent records.

The dashboard shows provisional spend distinctly so the user knows it is a live estimate, not settled history.

**Bank SMS is mostly not spend.** OTPs, balance updates, promos, failed-payment notices, and credit alerts all carry rupee figures. Parsing requires explicit debit phrasing per issuer (`spent on`, `debited for`, `has been debited`), not just any rupee figure. Anything that does not match goes to a review file, not the store — an unparsed message is a gap; a mis-parsed one silently adds wrong numbers that the user acts on.

**SMS also includes transfers.** A payment-of-the-card-bill SMS is a debit but should be excluded like any other transfer. The existing transfer-detection rules run on SMS rows too, not just statements.

**Design note:** SMS alerts are lossy (carriers drop some) and amounts are rounded. Statements are the reconciliation backstop — SMS is what makes the chart live (within hours), but statements monthly are still the source of truth.

### Phase 4: Serving the Dashboard Live

****Same-WiFi serving (now built):** `tools/serve.py` starts a simple HTTP server on the LAN address (not localhost), so a phone on the same WiFi can open the dashboard and refresh it after each rebuild. Sends `no-store` cache headers explicitly — without them a phone caches `data.js` and keeps showing yesterday's numbers after a rebuild, which fails silently because the page renders perfectly. Mobile browsers cache the HTML file itself even with `no-store`, so share a versioned query param (`?v=2`) when telling the user to refresh, or they reload from memory. On the same WiFi with no login needed, this is fully hands-off between rebuilds.

```bash
python3 tools/serve.py        # http://<mac-lan-ip>:8000/
```

Why this approach:
- Nothing leaves the house.
- Rebuilds appear on refresh; no need to restart the server.
- Zero setup cost (no account, no install).

Limitations:
- Phone must be on the same WiFi (home only, no coffee shops).
- Mac must be awake (sleeping kills the URL).
- Wife cannot access it unless she is on the home network.

**Next step: Tailscale for access outside the house (gated on user, not agent):** A private network between your own devices where the Mac keeps serving, Tailscale changes which network can reach it, and traffic stays device-to-device encrypted (never transits a third party). Setup on your personal Mac + phone (both free tier), then share the Mac node with your wife's Tailscale account via `https://login.tailscale.com` (Machines → Share). She signs in with her own account; no password needed. Mac sleeping still kills the URL, and permanent 24/7 availability requires an always-on machine holding the full financial history — a bigger trust decision, not assumed here. This requires account creation and device auth on three devices (your Mac, your phone, her phone/device), which is better started with the user sitting at the laptop. Not an agent workflow; captured here as the planned next phase after SMS export lands.

### Phase 5: Scheduled (launchd / Cron)

Not yet built. Once email and SMS ingest are done, a launchd job (macOS) or cron (Linux) polls ingest + build on a timer. The HTML is served by the same server (`tools/serve.py` wrapped in launchd), so rebuilds appear on refresh.

**The job must be idempotent:** running twice must not change the store. IMAP polling marks messages as seen after importing them; SMS forwarding appends with `Message-ID` dedupe. This way a power failure mid-import leaves things at the last clean state.

**The job logs to a file, not silent.** A poller that fails silently is worse than no poller. `/tmp/spends-ingest.log` captures both the transaction count and any parse errors. Check it weekly; if errors appear, an issuer changed their SMS format or email sender address and new rules are needed.

**The server must also be wrapped in launchd** so it survives logout and wake from sleep. See `references/auto-ingest-phases.md` for the plist template that keeps both the server and the ingest poller running.

See `references/auto-ingest-phases.md` for launchd plist and cron setup, and the reasoning for App Password (not OAuth) and why the dedicated mailbox is safer than a webhook. Wrapping both the server (`tools/serve.py`) and poller in launchd keeps them running across logout and wake from sleep.

## Setup

1. Clone the repo or ensure the structure exists:
   ```
   .
   ├── config/
   │   ├── accounts.json       (account IDs, types, transfer patterns)
   │   ├── categories.json     (merchant regex → category)
   │   └── recurring.json      (rent, SIPs, EMIs, subscriptions)
   ├── secrets/
   │   ├── pdf-passwords.json  (gitignored; copy from .example)
   │   └── pdf-passwords.example.json
   ├── data/
   │   ├── raw/                (incoming PDFs)
   │   ├── text/               (extracted statement text, for auditing)
   │   └── transactions.json   (the store, gitignored)
   ├── dashboard/
   │   ├── index.html
   │   └── data.js             (generated by build.py)
   ├── src/
   │   ├── core.py             (model, dedupe, enrich)
   │   ├── build.py            (store → dashboard)
   │   └── import_pdf.py       (PDF → store)
   └── tools/
       ├── demo.py             (generate fake data for dashboard preview)
       └── selftest.py         (38 checks: parsing, dedupe, rules)
   ```

2. Install `pdftotext`: `brew install poppler` (macOS) or `apt-get install poppler-utils` (Linux).

3. Copy the password template:
   ```bash
   cp secrets/pdf-passwords.example.json secrets/pdf-passwords.json
   ```

4. Verify the pipeline (does not touch real data):
   ```bash
   python3 tools/selftest.py
   ```

5. See a demo:
   ```bash
   python3 tools/demo.py && open dashboard/index.html
   ```

## Config Files You Maintain

### config/accounts.json

Defines your accounts, their statement senders, and (legacy) transfer patterns:

```json
{
  "sbi_aurum": {
    "label": "SBI Gold Credit Card",
    "type": "credit_card",
    "issuer": "SBI",
    "transfer_patterns": []
  },
  "icici_savings": {
    "label": "ICICI Bank Savings",
    "type": "savings_account",
    "issuer": "ICICI",
    "transfer_patterns": ["payment.*due", "credit.*card.*payment"]
  }
}
```

Account IDs are how you name PDFs and how the parser knows which account a transaction belongs to. Transfer patterns are regexes matched against narrations on savings/checking accounts — matches are marked as transfers and excluded from spend totals. Keep patterns conservative and card-payment-specific; structural pairing by IMPS/UPI reference (not regex) catches internal transfers between your own accounts correctly.

### config/categories.json

Merchant regex → category mapping:

```json
{
  "Food & Dining": [
    "swiggy", "blinkit", "zepto", "cafe", "restaurant", "pizza"
  ],
  "Travel": [
    "uber", "ola", "rapido", "makemytrip", "goibibo", "flight"
  ],
  "Shopping": [
    "amazon", "flipkart", "myntra", "mall"
  ]
}
```

Matches are case-insensitive. The first matching category wins. Any transaction with no match stays `Uncategorized` (not guessed). **Grow this file from the review queue** — after each import, `data/review-queue.csv` lists unknowns ranked by size; add ten rules and re-run `python3 src/build.py`.

**Amount bounds for pinning bookings:** When a booking platform charge (MakeMyTrip, Booking.com) has a narration that does not name the product (e.g., "EMI MAKEMYTRIP" instead of "EMI MAKEMYTRIP HOTEL"), and you have a booking confirmation that says what it was (hotel vs. flight), use `min_amount` and `max_amount` to pin that one charge:

```json
{
  "_block": "KNOWN BOOKINGS. A booking platform's narration names the platform, never the product, so a MakeMyTrip charge cannot be told apart from a flight or a hotel by text alone. Where the booking confirmation says what it was, pin it here. Amount-bounded so it matches that one charge and nothing else.",
  "Travel": [
    {"pattern": "makemytrip", "min_amount": 47726, "max_amount": 47726, "subcategory": "Hotels", "merchant": "Hotel Classic by Venue (MakeMyTrip)"}
  ]
}
```

The bounds ensure this rule does not swallow other MakeMyTrip charges (flights, bus tickets, other hotel bookings) that happen to be a different amount. This is critical for trip reconciliation: most MakeMyTrip charges are generic "Booking platform" spend; the few you can verify (via booking email) become "Hotels" or "Flights".

**Pitfall:** Overly broad regexes swallow unintended merchants. "amazon" will match "amazingly" if you're not careful. Use word boundaries or test before committing: `python3 -c "import re; print(re.search('amazon', 'amazingly', re.I))" `. Add `-related` or `_api` anchors if needed.

**Direction awareness:** Some patterns apply only to debits or credits. For example, a pattern on a savings account should exclude **debits** (CRED/CheQ/bill-aggregator card-bill payments, legitimate spend) but **NOT credits** (a salary credit from {{EMPLOYER}}, which is income, not a transfer) — this matters especially if your employer's name happens to coincide with a bill-aggregator app name. Use separate debit and credit pattern lists if the same merchant name can have opposite meanings: `"transfer_patterns_debit": [...], "transfer_patterns_credit": [...]`.

**Pitfall — card bill payments print as debits, not credits.** ICICI (and some other issuers) record card bill payments on a savings account as **debit** rows, not credits. A rule like `"direction": "credit"` on a card-payment transfer pattern will never fire, leaving ₹20–40k monthly in spend that should be excluded. Keep the rule direction-agnostic, or explicitly use `"transfer_patterns_debit"` when you know the direction from the statement format.

### config/reimbursements.json

Credits that offset spend from earlier debits (friends settling up, refunds). **Reimbursements must be entered manually** — there is no automatic way to tell a reimbursement from a gift or salary top-up by narration alone, and guessing wrong silently erases real spend from the totals.

```json
{
  "reimbursements": [
    {
      "label": "Singapore trip - group settlement",
      "pattern": "{{RELATIVE_NAME}}",
      "account": "icici_savings",
      "min_amount": 73000,
      "max_amount": 74000,
      "date_from": "2026-09-01",
      "date_to": "2026-09-30",
      "offsets_split": [
        {"category": "Travel", "amount": 39948.16},
        {"category": "Entertainment", "amount": 33530.84}
      ],
      "note": "Net settle-up for the whole trip, not a single purchase. Settlement lagged the original charges by 3.5 months; same-month matching would miss it. Proportional split to what was actually paid."
    }
  ]
}
```

Reimbursements are structured as:
- `pattern`: Regex against the **credit** narration (the money coming back).
- `account`, `min_amount`, `max_amount`, `date_from`, `date_to`: Filters to match exactly one credit and avoid false positives on recurring counterparties. **All of these together uniquely identify one real reimbursement** — amount bounds are not optional.
- `offsets_category`: Single category when the reimbursement covers one category.
- `offsets_split`: Array of `{category, amount}` when one settlement squares up several. Amounts must sum to the credit.
- `label`, `note`: Shown in the dashboard; the note explains why this is a reimbursement so your future self knows what to look for if it reappears.

The dashboard shows gross spend, reimbursed amounts, and net — it never silently shrinks a number. When a settlement lags the original charge (e.g., concert tickets booked in June, friends settle in September), amount + date bounds are the glue that links the two events months apart.

**Pitfall:** No automatic detection. A pattern matching a family member's name on a settlement will net it off even if the original charge was not from your group. Check that the original debit(s) exist and sum correctly before configuring the reimbursement. A settlement amount that differs from the original debit suggests partial payment or a reconciling detail — verify the math.

**Pitfall:** A broad pattern (e.g., just the family member's surname) will match every transfer from that family member. Use amount bounds to isolate the one reimbursement: if the settlement is ₹73,479 for this trip only, set `min_amount: 73000, max_amount: 74000` so it never matches a ₹35k transfer to the same account.

### config/cards.json

Credit card limits, points, milestones, and benefit rules. See `references/credit-card-facts-and-benefits.md` for the full philosophy — nil-fee variants have different thresholds than published tables, and facts come from statements, not blogs.

Structure:

```json
{
  "_README": [...],
  "cards": {
    "card_id": {
      "label": "Card Name",
      "cycle_start_day": 15,
      "point_value_paise": null,
      "milestones": [],
      "earn_rates": [],
      "excluded_categories": ["Rent", "Investments"],
      "confidence": "assumed",
      "source": null,
      "verified_on": null
    }
  }
}
```

- **Limits, points, available balance**: Read from statements by `src/cards.py`. These are facts, not guesses.
- **Milestones, point_value_paise, earn_rates**: Entered by hand and must carry a confidence level. Nil-fee card thresholds differ from public benefit tables. Do not guess — leave empty until verified against your cardholder T&C.
- **confidence**: "confirmed" (verified against T&C) or "assumed" (from published tables, pending verification).
- **Pitfall — lounge thresholds on nil-fee cards:** Published tables describe the fee-paying versions. A nil-fee variant might have a different threshold (2L vs. 1.5L). Do not display a milestone until it is confirmed, or spending decisions will be based on a plausible guess that turns out wrong.

### config/recurring.json

Your commitments (rent, SIPs, EMIs, insurance, subscriptions):

```json
[
  {
    "label": "Home Rent",
    "category": "Housing",
    "account": "icici_savings",
    "expected_amount": 35000,
    "tolerance_pct": 12,
    "cadence": "monthly",
    "active_from": "2026-05",
    "merchant_pattern": ".*landlord|.*rent.*"
  },
  {
    "label": "Debt Mutual Fund SIP",
    "category": "Investments",
    "account": "icici_savings",
    "expected_amount": 10000,
    "tolerance_pct": 5,
    "cadence": "monthly",
    "merchant_pattern": ".*zerodha|.*iccl.*"
  },
  {
    "label": "Home Loan EMI",
    "category": "Loan EMI",
    "account": "hdfc_savings",
    "expected_amount": 38500,
    "tolerance_pct": 8,
    "cadence": "monthly",
    "merchant_pattern": ".*home.*loan|.*emi.*"
  }
]
```

Each commitment has:
- `label`: The name (appears on the heatmap and in reports).
- `category`: Where this appears in the category breakdown (optional).
- `account`: Which account to monitor (optional; if omitted, searches all accounts).
- `expected_amount`: The standard monthly amount. Orange cells = amount outside tolerance; missing cells = no debit found.
- `tolerance_pct`: How much variance before flagging as unusual (default 10%). Rent with utilities might be 35k–38k; set tolerance to 12.
- `active_from` / `active_to` (optional): Months when the commitment applies. Rent that started in May 2026 should have `"active_from": "2026-05"` — months before that will not show red when missing, only a faint dot.
- `merchant_pattern`: A regex on the transaction narration to detect the debit.
- `cadence`: Currently always `"monthly"` (others planned).

**Multi-leg transactions:** Some commitments arrive in multiple debits (a ₹30k SIP split as 3×₹10k, a ₹50k rent plus ₹5k utilities). The heatmap sums all matching transactions in a month — if you expect ₹35k and see ₹35,500 across three rows, it is green. **`expected_amount` MUST be the total per month**, not per leg. If your SIP arrives as 3×₹10k, set `expected_amount: 30000`, not `10000`. **Pitfall:** Setting `expected_amount: 10000` for a ₹30k SIP (3 legs of ₹10k) causes the heatmap to show orange every month: the sum of three legs (₹30k) exceeds the expected ₹10k, flagged as unusual. The rule is correct; the config is wrong. Set `expected_amount` to the actual **monthly commitment** your bank statement shows, not the per-transaction leg.

The dashboard shows a heatmap (Recurring Commitments) where each row is a commitment and each column is a month. A cell is:
- **Green:** Fired as expected (within tolerance).
- **Orange:** Fired at an unusual amount (outside tolerance).
- **Red (dashed border):** Missing (expected amount not found, and the account has statement data for that month).
- **Striped (transparent):** No statement imported (account had no data for that month; not a miss, just unknown).
- **Faint dot:** Inactive (the commitment had not started yet, or already ended).

The heatmap is the second place to look after the KPI cards — if red cells appear, something went wrong and you need to investigate.

**Pitfall:** If a commitment is split across multiple transactions (SIP legs, rent + utilities), you must use a broad enough merchant_pattern to catch all of them, and the `expected_amount` is the **total** not one leg. If you set `expected_amount: 10000` for a ₹30k SIP expecting three ₹10k legs, it will flag as orange every month.

**Salary as a recurring commitment with step-ups:** Salary can change at known dates (TDS application, promotion, job change). Capture this with segments:

```json
{
  "label": "Salary ({{EMPLOYER}})",
  "pattern": "{{employer}}.*salary|emoluments",
  "account": "hdfc_salary",
  "cadence": "monthly",
  "segments": [
    {"period_from": "2025-11", "period_to": "2026-03", "expected_amount": 246201},
    {"period_from": "2026-04", "period_to": "2026-11", "expected_amount": 207113},
    {"period_from": "2026-12", "period_to": null, "expected_amount": 250000}
  ]
}
```

The matcher picks the segment containing the month and uses that month's expected amount. A ₹250,000 salary starting Dec 2026 that does not appear in any prior statement is a **future amount** — the forward plan marks it `income_confirmed: false` with the message "stated but not yet in any statement". Once a Dec statement confirms the deposit, the flag flips. This prevents a user planning spend against a raise that has not landed.

**Pitfall:** Do NOT use name-based patterns to match your own transfers. A pattern like `"{{YOUR_NAME}}"` will catch a ₹35k transfer to your own SBI account (legitimate transfer, should be excluded) but will ALSO catch a ₹35k payment to a relative with the same surname (legitimate spend, should NOT be excluded). The same narration cannot tell them apart. Use structural pairing by IMPS/UPI reference (which links debit on one account to credit on another) instead — it is accurate and requires both statements to be imported. For backward compatibility with single-account tracking, use strict amount bounds to reduce false matches: `"min_amount": 34000, "max_amount": 36000` on a loan EMI pattern so it does not catch other payments to the same beneficiary.

**Salary as a recurring commitment:** Salary can be tracked in recurring.json with step-up amounts by date range:
```json
{
  "label": "Salary (HDFC)",
  "pattern": "salary|emoluments",
  "account": "hdfc_savings",
  "cadence": "monthly",
  "segments": [
    {"period_from": "2025-04", "period_to": "2025-11", "expected_amount": 150000},
    {"period_from": "2025-12", "period_to": "2026-03", "expected_amount": 185000},
    {"period_from": "2026-04", "period_to": null, "expected_amount": 207000}
  ]
}
```
The `segments` array lets salary step up on a known date (TDS applied, promotion, job change, etc.). The matcher picks the segment containing the month and compares against that month's expected amount. This reveals when salary is late or arrives at a different amount — both are real signals.

## Forward-Looking Planning: Next Month

The first panel in the dashboard is a forward plan for the next month: income expected, commitments already owed, planned investments, typical essentials, and the remaining amount for discretionary spending. This requires two calculations:

### 1. Compute Forward Estimates from Historical Medians

For committed (rent, EMI, bills) and essential (groceries, fuel) categories, take the **MEDIAN** (not mean) of the trailing 6 months, excluding the current partial month:

```python
median_committed = np.median([May_amt, June_amt, July_amt, Aug_amt, Sept_amt, Oct_amt])
median_essentials = np.median([May_essentials, June_essentials, ...]) 
```

**Why median, not mean:** A mean includes spikes (one festive month, one repair) and silently raises the ceiling, which is the opposite of what a limit is for. A median ignores the spike and gives the true typical month.

Investments are **planned, not historical**, because a SIP (e.g., Zerodha Coin ₹30k monthly) and discretionary stock buys both narrate as `ZERODHA / ICCL` with no distinguishing text. A six-month median of this lumpy series reads as zero in quiet months or ₹200k in high months — useless. Instead, use the explicit monthly commitment from `config/recurring.json` (₹30k SIP + ₹10k Khazana + ₹10k stocks buffer).

### 2. Mark Income as Confirmed or Not

Salary is a recurring commitment with segments (step-ups at known dates). When computing the forward plan, check whether the configured salary for next month has ever appeared in the past:
- **If it has landed before** (e.g., past statements show ₹2,07,113 in some month after TDS began), mark it `income_confirmed: true`.
- **If it has not** (e.g., ₹2,50,000 starting Dec 2026, but no statement yet shows Dec), mark it `income_confirmed: false` and display a warning: "stated but not yet in any statement".

This prevents planning spend against a raise that has not arrived. A ₹3L figure that reads as real until December arrives and the actual deposit is ₹2.5L is a real behavioral error; flagging the guess upfront fixes it.

### 3. Threshold and Per-Day Discretionary

```
threshold = income − committed − investments − essentials
per_day = threshold / days_in_month
```

Compare this against the **median discretionary spend** from trailing months (all spend not in committed/investments/essentials). If `discretionary_median > threshold`, the user normally overspends; the dashboard shows the gap and suggests skipping the stocks buffer (the explicitly marked skippable part of investments) to recover ~14% of the gap.

**Display the comparison plainly.** "You normally spend ₹1,78,950 discretionary. That is ₹70,362 more than this plan leaves." The next sentence is the user's choice: cut the habit, or accept the overspend.

**Pitfall:** Do not hide the comparison. A user who does not see the gap will plan as if it does not exist and will be surprised every month. A dashboard that says "your limit is ₹1,08,589" and shows nothing about typical spend is a trap.

### 4. Investment Flexibility

Investments have two sub-fields:
- `fixed`: Required commitments (SIP, EMI repayment).
- `placeholder`: Flexible / discretionary (stocks buffer, extra recurring top-up).

When the gap between threshold and typical discretionary is tight, the placeholder can be skipped to recover funds. The dashboard shows this explicitly: "or skip the ₹10,000 stocks top-up, which only closes 14% of it."

**Pitfall — a placeholder is still an investment, not spend.** Money into stocks has not left net worth. Don't display the skippable part as "discretionary to cut"; keep it in the investments band and only de-italicize it if the user chooses to reduce it. The band structure (committed, invested, assets, day-to-day) should not change based on one month's decision.

## Workflow

### Dashboard UI and Sections

The dashboard is organized into tabs (deep-linkable by hash: `#plan`, `#overview`, `#cards`, etc.):
- **Next month** (`#plan`): Forward plan as above.
- **Overview** (`#overview`): KPI cards and monthly bar chart with drill-down.
- **Where it went** (`#where`): Category breakdown and top merchants.
- **Cards** (`#cards`): Limits, utilisation, points, milestones, and redemption options.
- **Cashflow** (`#flow`): Income, commitments, investments — the detail behind the next-month plan.
- **Recurring** (`#recurring`): Heatmap of commitments and their status (green/orange/red).
- **International** (`#intl`): Spend that crosses borders, split into its real parts.
- **Transactions** (`#txns`): Table with search, sort, and drill-down.

**Mobile layout:** Below 820px, the sidebar becomes a fixed slide-over (off-screen until you tap the ☰ Menu button) and tables scroll sideways rather than squeezing columns. This preserves legibility on 390px screens. **Pitfall (CSS order):** Mobile overrides must appear AFTER desktop rules — equal specificity means later wins. If the mobile block is defined early and desktop rules come after, every shared override is silently dead. The workaround is to place mobile rules last in the stylesheet, with a comment saying they must stay there.

**Pitfall (overflow-x on table elements):** Setting `overflow-x: auto` on a `<table>` does nothing — tables are not scroll containers in CSS, so the rule fails silently. The page grows sideways instead, breaking layout on narrower screens. Put the scroll rule on the **card container** wrapping the table, which is the actual scroll container. This catches wide tables, grids, and charts alike regardless of nesting depth.

**Pitfall (hidden scroll affordance):** A scroll container with no visible edge reads as truncated data — the user sees a column end at the screen edge and assumes the data is missing, not that it scrolls. Add a fade gradient on the right edge so something is visibly swipeable, and keep the scrollbar visible. Use `background-image: linear-gradient(to left, ...); background-attachment: local;` on the card and `::-webkit-scrollbar` styling.

The monthly spend bar chart supports drill-down by month. Clicking a bar narrows the view to that month, showing its top categories and a reset button. This is critical for anomaly spotting: September may show ₹4.88L spend (alarming), but the breakdown reveals ₹1.41L Ather (one-time capital asset) + ₹1.15L investments (not lifestyle spend), so the discretionary part is actually normal.

The spend is split into five bands:
- **Committed** (35%): rent, EMI, taxes — owed before you decide anything. Cannot be cut next month.
- **Invested** (14%): Zerodha SIPs, mutual funds — left the account, not your net worth. Counts as outflow but not consumption.
- **Assets** (4%): gold, the scooter — bought once and kept. Not a habit to cut.
- **Day-to-day** (59%): dining, shopping, travel, entertainment — the only controllable dial. This is where spending reductions happen.
- **Left** (balance): income minus the above.

Each band is defined inline so the user understands what moves it. "Controllable" is ambiguous (all five move based on choices in some way); "Day-to-day" is specific and implies daily/weekly habit changes.

**Pitfall — recurring rules override category rules.** When Khazana gold should land in Assets, not Investments, the recurring rule that runs first must carry a subcategory. Without it, the drill-down shows "Unsplit" instead of gold. This is invisible in the top-level bar but breaks category analysis.

### Initial Setup

1. Gather the last 6 months of statements for each account (PDF).
2. Fill in `config/accounts.json` with your accounts and transfer patterns.
3. Fill in `config/recurring.json` with your rent, SIPs, EMIs, insurance, subscriptions.
4. Run the first import:
   ```bash
   python3 src/import_pdf.py data/raw/*.pdf
   python3 src/build.py && open dashboard/index.html
   ```
5. Check the Recurring Commitments heatmap for missing/unusual cells.
6. Check the review-queue CSV for top unknowns; add 10 regexes to categories.json.
7. Rerun `python3 src/build.py`; repeat until uncategorised spend is <5%.

### Monthly Refresh

1. Export this month's statements as PDFs from each bank.
2. Place them in `data/raw/` (filename must contain account id).
3. Run:
   ```bash
   python3 src/import_pdf.py data/raw/*.pdf
   python3 src/build.py && open dashboard/index.html
   ```
4. Scan the Recurring Commitments heatmap (red = missing, orange = unusual).
5. Scan uncategorised spend percentage; if >5%, add rules to categories.json.
6. Check the printed totals (transaction count and spend) against the previous run.
7. Archive the month: `git add -A && git commit -m 'Nov 2026'` (do NOT commit financial data — gitignore blocks this).

**Pitfall:** Do not loop re-running when totals don't make sense. Stop and use
the fixtures (`tools/selftest.py`) to verify the logic is sound, then check
config files for wrong amounts/patterns. Re-running with the same input never
solves a config error.

### Recategorising History

1. Edit `config/categories.json` or `config/recurring.json`.
2. Run `python3 src/build.py` — the whole store is re-enriched.
3. All past transactions get new categories/recurring status retroactively.
4. No transaction IDs change; no data is lost.

## Common Pitfalls

**PDF text extraction fails silently.** Always check `data/text/<statement>.txt` after the first import of a new issuer. If it is <200 chars, the PDF is scanned; it needs OCR.

**Transfer patterns are too broad.** A pattern like `"payment"` matches "rent payment". Overly broad patterns hide spend. Test the regex before committing: `python3 -c "import re; print(re.search('payment', 'rent payment', re.I))"`. Use word boundaries if needed. Never use name-based patterns — they cannot distinguish transfers between your own accounts from payments to relatives with the same surname.

**Name-based transfer rules hide legitimate transfers.** A pattern matching your surname (`"{{YOUR_NAME}}"`) will catch both a transfer to your own SBI account AND a payment to your relative. This hides the transfer and also hides the payment (you never see spend there). Use structural pairing by IMPS/UPI reference instead — it is accurate and requires both statements to be imported.

**Uncategorised spend is ignored.** If you skip the review queue, the same merchants appear under `Uncategorized` every month. Spend 5 min adding ten rules and the coverage jumps to 90%. Do this when you add a new card — do not punt until year-end.

**Recurring patterns miss direction.** A pattern meant to exclude card-payment transfers to a bill-aggregator should exclude **debits** (you paying the bill) but NOT **credits** (a salary credit from {{EMPLOYER}}). Use `"transfer_patterns_debit"` and `"transfer_patterns_credit"` separately when the merchant name has opposite meanings.

**Multi-leg commitments are flagged as unusual.** If a ₹30k SIP arrives as three ₹10k debits, and you set `"expected_amount": 10000`, the heatmap will flag it orange every month because it sums to ₹30k, not ₹10k. Set `expected_amount` to the **total** (₹30k), not one leg (₹10k).

**Uncategorized rows lack data to infer amount.** When enriching, if a transaction is split across multiple merchant rules (unlikely but possible), preserve the original field values so `re-enrich` from config does not lose precision. The store keeps the raw narration; dedupe will never fire on a manually-set merchant field.

**Recurring patterns are too lenient.** A merchant pattern like `"sip"` matches "SIP-related charges" from your broker that are NOT your SIP. Test with a month where you know the SIP fired, then check for false positives in the heatmap.

**Amounts in recurring.json don't match reality.** A subscription silently raises its price. The heatmap will show orange for "unusual amount"; check what the new price is and update the config.

**Rent split with roommates does not leave a credit to net out spend.** If you paid rent on behalf of roommates and they settled up with you in-kind (covering your dining, utilities, other shared expenses) via Splitwise, the settlement was never a cash transfer. The rent debit (₹35k) happened and stayed; the offset was in-kind split of other household spend, not a credit back to your account. Spend appears to be inflated by the shared amount; you cannot recover it as a reimbursement without a cash credit transaction in the statements. Annotate this in config/recurring.json and leave the spend as-is: it happened, but it was shared, not solo.

**Anomaly detection requires drill-down, not thresholds.** A category that is 3x higher than average might be a trip (legitimate, one-time), or it might be unchecked spending. The dashboard's drill-down (category → subcategory → merchants) is the enabler for human anomaly spotting: click Shopping to see Clothing ₹1.8L, Marketplace ₹89k; then click Clothing to see that ₹1.8L is 46 transactions spread over a year (₹39 each), not a sudden spike. Subcategories are configured in `config/categories.json` so you can grow them incrementally. No transaction should stay Uncategorized at the merchant level for more than one month; tag the merchant and the subcategory appears automatically on the next `build.py` run.

**PII in tracked files before pushing to GitHub.** `data/review-queue.csv` and `data/offset-candidates.csv` contain full names, phone-number UPI handles (`7674894398@ybl`), and account fragments of other people. These are intermediate work files and should never be tracked or pushed. Add them to `.gitignore` and remove from git history before the first push to a public repo: `git filter-repo --path data/review-queue.csv --path data/offset-candidates.csv --invert-paths`. Do not push with `--force` if others have cloned.

**Income looks too low because salary transfers are excluded.** If your salary goes to one account and transfers to another get caught by a transfer pattern, the salary is gone. Direction-aware patterns fix this: exclude DEBITS to your credit card, not CREDITS from your employer. Similarly, a {{EMPLOYER}} salary credit should not be marked as a transfer.

**Funding a bill payment from another account looks like expense.** A home loan EMI paid by transferring money from HDFC to SBI (HDFC→SBI ₹30–40k monthly) will appear as a ₹30–40k debit on HDFC even though the real EMI is ₹35k debited inside SBI. Before SBI statements were imported, this looked like legitimate monthly spend. Once both statements are imported, structural pairing by reference number links the HDFC debit and SBI credit, excluding both as an internal transfer. Import savings statements for any account that funds loans, EMIs, or bill payments.

## Testing

Run `python3 tools/selftest.py` to validate:

- Date parsing (DD/MM/YY, DD-Mon-YY, ISO)
- Amount parsing (Indian grouping: 1,23,456.78)
- Deduplication (same txn, same amount, same date = no duplicate)
- Transfer detection (savings debits matching patterns = excluded)
- Categorisation (regex matching, first match wins, no guessing)
- Recurring detection (expected amount ±10% = green, >±10% = orange)
- Aggregation (monthly sums, category splits, KPI rollups)
- Dashboard data structure (valid JSON, dates align, totals match)

All 38 checks are deterministic; passing means the pipeline is correct. They do not touch real financial data.

**Verification by rendering, not by computed style:** When checking whether a layout fits at a target width (e.g., 390px), do not rely on `element.scrollWidth > viewport.innerWidth` assertions — they can pass while text is visibly clipped. Instead, render the page at the target width and **look at a screenshot** to catch invisible clipping. Computed-style checks are too coarse. Clipping manifests when a scroll container exists but the user does not realize it is scrollable, leaving sentences mid-word at the screen edge.

## Verify by totals, never by eyeball

After any change to `enrich()` or a config, re-run `build.py` and compare the
printed transaction count and spend total against the previous run. If a total
moves and you did not intend it to, stop and find out why. Both of these were
invisible in the UI and were caught only by the totals:

- A `continue` placed before the loop appended the row **deleted** the
  transaction, and because `build.py` re-saves the store the loss was
  persisted to disk. Count went 1773 → 1772. Never `continue` in the enrich
  loop before the append; use a flag and fall through. This is the
  silent-persistence trap: you modified code, re-ran once, saw no error,
  and did not actually re-examine what re-ran until totals broke weeks later.
- Adding `"direction": "credit"` to the card-bill-payment rule moved ₹39k into
  spend, because **ICICI prints card bill payments as DEBIT rows**. Keep that
  rule direction-agnostic.

**Pitfall — re-running changes the store when it should not.** The store is
append-only with dedupe by txn_id. `build.py` re-enriches the whole store, so
changing a rule changes history. This is intentional. But if you have a bug in
the enrich logic (a `continue` that skips the append, a transaction you
manually deleted, a rule that did not match because the narration changed), you
will persist that bug back into the store on the next `build.py` run. Always
compare counts before and after a config change. If the count changes and you
did not add statements, you have a logic bug. Fix it, then manually restore the
store from backup or git (the store is gitignored but git can recover it if you
have not committed yet).

## Recurring Commitments: 'pending' vs. 'missing'

When a recurring commitment does not fire in a month, the heatmap can show it as 'pending' (not yet arrived, but statement cuts early) or 'missing' (should have arrived, but is absent). Confusing these hides real anomalies. 'Pending' must be guarded heavily:

**The core mistake:** Conflating "the statement cuts before the usual date" with "this transaction has not arrived yet". If a salary normally lands on the 30th but the statement cuts on the 5th, it is pending — correct guard. But if a salary normally lands on the 5th and the statement shows transactions on the 6th and later, the transaction missed — it is not pending, it is missing. And if the statement ends on the 14th, and salary normally arrives on the 30th, you cannot yet say whether it is missing; you must wait for the full month's statement.

The distinction: **only the NEWEST month is allowed to be pending, and only if the statement truly ends early** (no transactions after the typical day). For any earlier month, the statement period is closed; a gap means the transaction did not happen.

**Rules for 'pending' (guards that must all be true):**

1. **Only apply to the NEWEST month.** For any earlier month the statement period is closed and no transaction is pending.
2. **Require at least 3–5 prior occurrences** of the typical day before trusting it. One or two observations is noise; excusing a miss on noise is how a skipped payment disappears from the heatmap. Example: yes, salary landed on the 30th in August and September, but that is only two data points; if it missed in October and you excuse it as "pending" because it arrived the 30th twice before, you hide a real skip.
3. **The typical day comes from the median of hit_days** (days the commitment actually fired in months where it appeared), not a static config field. Salary lands on the last working day and shifts 29th/30th/31st depending on the month and weekends. Rents vary with utility bills. Trust the data, not the config.
4. **Guard with a hard end-of-data check.** If the statement has transactions dated **on or after the typical day**, but the commitment is missing, mark it missing (red), not pending. Pending only when the statement objectively ends before the typical day — no transactions on or after it.
   - Example: If salary normally lands on the 30th, and the statement runs through the 31st (latest transaction is Nov 31), but salary is missing, it is red, not striped. The statement had its chance.
   - Example: If salary normally lands on the 30th, and the statement ends Nov 25 (no transactions after), it is pending. The statement may be incomplete.

The heatmap's purpose is early anomaly detection. A tracker that flags every current month 'pending' trains the user to ignore it. Better to flag missing truly, show 'pending' only when all four guards pass, and let the user follow up when the full statement lands. A real missed payment should be red, not an excuse for 'not yet'.

## Rule ordering and flags that bite

- **Recurring rules run before category rules** and overwrite the category, so
  they must carry their own `subcategory` or the drill-down shows a meaningless
  "Unsplit" for the biggest commitments.
- `is_transfer` must be set for **both directions**. Setting it on debits only
  leaves card bill payment credits counted as inflow — ₹19L of money that never
  arrived. Spend is unaffected (it counts debits only), so this hides in any
  spend-side check.
- Geographic and other fallback rules go **last**, or a foreign trip collapses
  into "on-trip spend" instead of resolving into its real parts.

## Transfer pairing needs a fallback

Reference-number pairing only fires when both statements print the reference in
a shape one regex can find, and often they do not. Add a second pass: identical
amount, opposite direction, different accounts, within 2 days. Keep it strict —
at these amounts a false pair erases real income.

When the funding account's statements are not imported for a period, neither
pass can fire. Then only the sender's typed remark (`Self transfer`, `Internal`)
identifies the credit as your own money. Match it, or the receiving leg reads as
income and inflates that month.

## Classification judgements that change the conclusion

Do not collapse these — each one silently changes what the user decides:

- **Investments are not spend.** Money into a broker or gold has not left net
  worth. Counting it as spend makes every saving month look like overspending.
- **Taxes are not discretionary.** Left Uncategorized they sit in Discretionary
  and make lifestyle spend look lakhs worse than it is.
- **A deposit is not rent.** Refundable money is an asset. Flag it for
  confirmation rather than folding it into the category total.
- **A one-off capital purchase does not belong in a habit category.** A ₹1.4L
  vehicle inside Shopping wrecks every month-on-month comparison.
- **Spikes must be measured against a category's median month**, never its mean.
  A mean includes the spike and hides it. Require both a large multiple and a
  large absolute excess, or small categories scream constantly.

## Report what could not be measured

- Check for **real salary**, not any credit. Small interest credits made 13
  months look salaried when only 7 were, which inverted the savings rate.
- A savings-rate or surplus figure spanning months without income is
  meaningless. Say so beside the number instead of letting it read as signal.
- Put the uncategorised share in every summary. Person-to-person UPI dominates
  it and may be lending rather than spending — a material difference.
- Note when statement imports are incomplete. Salary statements that start in
  April 2026 cannot verify income before that. Do not infer it from one month's
  data; ask the user to export historical statements or note it as a gap. A
  salary that was higher before TDS is a real finding only if both receipts
  (before and after) are imported.

## Own-name transfers must be matched by NAME

The account holder's own name on the far side of a transfer means the money
moved between accounts. Match it explicitly in the category rules - do not
leave it to the pairing logic, which needs the RECEIVING statement to exist.
Months where only one side is imported slip through, and own-account funding
gets read as spending or as gifts to family. Finding the real full name is the
key step: it appears in the salary narration (`SAL-<FULL NAME>`) and in
`SELF TRANSFER` remarks.

Use the distinguishing given name, not the family prefix - relatives share the
first two words, and a loose pattern erases genuine transfers to them.

After adding it, re-check BOTH legs: the debit leaving and the credit arriving
must both carry `is_transfer`, and the spend those funds pay for must still be
counted where it actually leaves. Verify no month sends money to an account
lacking statement coverage that month - that hides spend rather than
double-counting it.

## 'Not due yet' must never excuse a real miss

A commitment absent from the newest month is usually just a statement cut
before the due date, and flagging it red every month trains the user to ignore
the heatmap. Two guards are mandatory before suppressing the flag:

- **Only the newest month can be partly covered.** For earlier months the
  statement period has closed, so a gap means the charge did not happen.
  Without this, a genuinely missed EMI is explained away because no
  transaction happened after the 5th and absence of rows is misread as
  absence of statement.
- **At least three prior occurrences** before trusting a typical day. One or
  two observations is noise, and excusing a miss on noise deletes the signal.

Derive the typical day from when the item ACTUALLY fired, not from config -
real dates drift with weekends and bank holidays.

## Cards: read the statement, never a benefit table

Limits and point balances are machine-readable in most statements. Points live
in a summary block whose values sit two or three lines BELOW the header, so
search forward from the header within a window rather than matching same-line.

Nil-annual-fee variants are the trap: published tables describe the fee-paying
retail cards and their milestone and lounge terms differ. Every hand-entered
rule carries `source`, `verified_on`, `confidence`, and anything `assumed`
renders as unverified. A confidently wrong milestone is worse than an admitted
gap - someone spends real money chasing a threshold that does not apply.

Check whether the card is zero-fee BY DESIGN; if so the published terms are
the terms held and the caveat does not apply.

Watch for near-miss currencies: a wallet's own points may redeem at Rs.1 while
the card's reward points are a different currency entirely with no published
conversion. Pricing one off the other overstates the balance several-fold.
Leave the valuation null and say ranking is impossible.

Two more: milestone progress must use the ISSUER's window (preceding month,
preceding calendar quarter), not the calendar month used elsewhere; and card
spend must count debits ON the card account, never the net spend that excludes
bill payments as transfers.

## Before the first push to a remote

Audit what is TRACKED, not just what `.gitignore` names. Generated review and
candidate CSVs carry counterparty names, phone-number UPI handles and amounts
belonging to OTHER people. If they were ever committed, gitignoring them now
changes nothing - purge them from all history first, while the repo still has
no remote and the rewrite is free.

Make `.gitignore` deny-by-default for data directories with explicit allows.
Naming files one by one is why they were tracked: the next generated file is
ignored automatically instead of waiting to be noticed.

The repo must be PRIVATE. Configs legitimately contain salary figures,
landlord and family names, and own-name patterns - intrinsic to the rules, not
strippable.

## Supporting Files

- `references/indian-bank-narration-formats.md`: Patterns for extracting merchants from HDFC, ICICI, SBI, Axis, Yes, CITI narrations (UPI, IMPS, card POS, NEFT, RTGS, bounced payments). Use this when the extraction logic needs tuning or a new issuer is added.
- `references/scapia-card-statement-format.md`: Scapia Federal card statement structure (simple date-and-time-prefixed rows with optional refund/payment markers). Critical pitfall: fine print includes a worked example of interest charges that looks like transactions but is not; the date-and-time prefix distinguishes real transactions from the example.
- `references/multi-account-pairing-and-recurring-patterns.md`: How to design recurring rules without false positives (amount bounds, direction-aware patterns, multi-leg commitments). How multi-account pairing by IMPS/UPI reference works and why it is better than name-based transfer rules. Design patterns: simple monthly (rent), multi-leg (SIP), amount-bounded (loan EMI), direction-aware (salary vs. bill payment).
- `references/travel-reconciliation-workflow.md`: Reconcile group trips: booking confirmations + statements + reimbursement config. How to split a settlement across multiple categories when one settlement covers hotels, flights, and dining. Why settlement lags make date/amount bounds critical for matching.
- `references/auto-ingest-phases.md`: Email statement polling (IMAP, App Password), SMS alerts (mailbox as queue, provisional rows, no webhook), and scheduled ingestion (launchd / cron). App Password setup and idempotent polling. Wrapping both the server and poller in launchd so they survive logout and wake from sleep.
- `references/sms-phone-setup.md`: Step-by-step phone setup for SMS Backup & Restore on Samsung S22 Ultra (SyncTech app). How to export bank messages only, schedule daily backup to local storage, move the XML to the Mac via Google Drive or USB. Troubleshooting OpenMTP and verifying the backup arrived.
- `references/sms-ingest-design.md`: Deep dive: why a scheduled backup is idempotent and better than per-message forwarding. Why custom SMS apps require sideloading (Google restricts SMS permissions to the default SMS handler). How provisional SMS rows are superseded by statements without double-counting. Per-issuer parser rules (explicit debit phrasing, not guessing). Pitfalls of parsed transactions that are not spend (OTPs, balances, failed payments, credit alerts, card bill payments).
- `references/credit-card-facts-and-benefits.md`: Nil-fee card benefit rules (milestones, earn rates, lounge thresholds). Why published benefit tables describe fee-paying versions and confidence levels matter. How to extract card facts from statements vs. when to config-enter unconfirmed rules. Milestone windows (preceding month vs. preceding quarter) and point valuation traps.
