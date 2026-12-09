# Credit Card Facts and Benefits: What to Read, What to Config

## Philosophy

Every card held is a nil-annual-fee variant. Published benefit tables on blogs and comparison sites describe the fee-paying retail versions — fee waivers change milestones, lounge terms, and earn rates. So online data is a DRAFT, never a fact. Facts come from the statement; benefits stay "assumed" until verified against the cardholder T&C.

## What Is Read From Statements

The parser extracts these directly from PDFs:

- **Credit limit**: Printed in the statement header or balance section. Varies by issuer:
  - **Yes RuPay, Flipkart Axis, HDFC Diners**: Always printed.
  - **SBI Aurum**: Printed only on some months; not present in all statements. Track across multiple statements to confirm trend.
  - **ICICI Sapphiro, Scapia Federal**: Often omitted from the extracted text (may be in a header footer, or the card's limit is not printed at the issuer's option). Fall back to config.

- **Available limit**: When the issuer prints both limit and available, utilisation = (limit - available) / limit × 100. Otherwise marked "not printed". Never compute utilisation from spend — that silently means a different thing (cycle spend vs. balance owed).

- **Points closing balance**: Printed in the reward ledger. Ledger structure varies:
  - **Yes RuPay**: Summary row with 8 columns (opening, earned, bonus, redeemed, expired, closing, 30d-expiring, 60d-expiring).
  - **SBI Aurum**: Full points ledger incl. per-transaction earns and expirations. Search for the last closing balance row.
  - **HDFC Diners**: Opening + Closing balance in prose text, requires pattern matching.
  - **Scapia Federal**: Coins earned this statement; no running balance printed. Confuses a single-month view with cumulative. Do not display as a balance.
  - **ICICI Sapphiro**: Reward points on every transaction row, but no closing ledger line. The only card where you can derive per-merchant earn rates instead of assuming them.
  - **Flipkart Axis**: Cashback posts as rupees on the statement, so there is no points balance — value is realised in cash.

- **Statement date**: Used to order facts; newest statement per card wins (limits and balances are point-in-time).

## What Lives in config/cards.json

Everything NOT read from a statement goes here, and MUST carry a confidence level:

```json
{
  "cards": {
    "yes_rupay": {
      "label": "Yes Bank RuPay",
      "cycle_start_day": 15,
      "point_value_paise": null,
      "milestones": [],
      "earn_rates": [],
      "confidence": "assumed",
      "source": null,
      "verified_on": null
    },
    "flipkart_axis": {
      "label": "Flipkart Axis",
      "cycle_start_day": null,
      "point_value_paise": 100,
      "milestones": [],
      "earn_rates": [],
      "confidence": "confirmed",
      "source": "statement - cashback posts as rupee credit",
      "verified_on": "2026-11-15"
    }
  }
}
```

### Fields

- **cycle_start_day**: The day each billing cycle opens. For Yes RuPay it is 15th (statement period 15th–14th); Scapia it is 25th. Used to align calendar-month aggregation with the card's actual cycle when spending is split across a month boundary. Null when unknown or when the statement prints the cycle dates explicitly.

- **point_value_paise**: What ONE point is worth in paise on the **redemption route you actually use**. This is NOT a published rate; it is what you realize in practice:
  - Flipkart Axis cashback: ₹1 = 100 paise (realized in rupees).
  - SBI Aurum: Unknown (23,656 points, no redemption path decided).
  - Yes RuPay: Unknown (76 points, but if you redeem for flights vs. gift cards, value changes by 10x).
  - Null means the dashboard cannot rank cards by reward value — it shows only what they cost and earn.

- **milestones**: Optional spend thresholds with rewards. Nil-fee variants rarely print their exact thresholds in public documentation, and a confidently wrong threshold (e.g., claiming 2L lounge threshold when it is 1.5L) gets acted on silently. Leave empty unless verified against cardholder T&C.
  ```json
  "milestones": [
    {"threshold": 100000, "benefit": "Lounge access"},
    {"threshold": 500000, "benefit": "Dinner voucher"}
  ]
  ```

- **earn_rates**: Per-category earn rates (e.g., 5x points on flights, 2x on dining). Only derive these from statements if the issuer prints reward points on every transaction row (ICICI Sapphiro). Otherwise, leave empty.

- **excluded_categories**: Categories that never go on this card (e.g., Rent on most cards, Investments on some). Used by optimizers to avoid suggesting a card for a category it is not intended for.

- **confidence**: One of:
  - `"confirmed"`: Facts verified against the cardholder T&C (e.g., Flipkart cashback value is ₹1 because it posts as rupees on the statement).
  - `"assumed"`: Facts inferred from the public benefit table for the card's tier/variant. These are drafts pending verification against your actual T&C.

- **source**: Where the rule came from. For confirmed facts, cite the source ("statement", "cardholder T&C page 3", etc.). For assumed facts, note "published benefit table - [issuer blog URL]" with a link.

- **verified_on**: Date checked against the T&C. Leave null if not yet verified.

## Workflow: From Statement Facts to Benefit Rules

1. **Parser runs first**: `src/cards.py` reads statements and writes `data/card-facts.json` (limits, points, dates). These are facts, not opinions.

2. **Config adds the rest**: `config/cards.json` holds confidence-rated benefit rules. The dashboard shows both:
   - Fact columns: "Limit", "Utilisation", "Points" (from data/card-facts.json).
   - Gap rows at the bottom: "No point valuations are set", "No milestone thresholds confirmed", "Limits not printed on [cards]". Each gap explains why the panel cannot answer a question and what would unlock it.

3. **Verification checklist** (when you get time):
   - [ ] Log into the card's app or T&C page.
   - [ ] Find the lounge threshold (if any) and enter it in config.
   - [ ] Find the point redemption page; pick your preferred route (flights, gift cards, cashback).
   - [ ] Calculate the paise value: if redeeming 1000 points for a ₹500 gift card, point_value_paise = 50.
   - [ ] Enter the value and set confidence to "confirmed".

4. **Do NOT guess.** A plausible benefit that turns out wrong (e.g., assuming 2L lounge threshold when it is 1.5L) silently guides spending decisions. It is better to show a gap ("milestone not confirmed") than a false milestone.

## Statement Period Misalignment

Salary often lands after the statement cuts. Yes RuPay statement runs 15th–14th; if salary arrives on the 30th, it is pending for the 15th–31st and will appear on the 1st–14th statement next month. This is not a missed payment; it is a calendar artifact.

### Pending vs. Missing

**Pending rule:** Only the newest month is allowed to be pending, and only when the statement truly ends early. For any earlier month the period is closed; a gap means the transaction did not happen.

Guards:
- Require **3+ prior observations** of the typical arrival day. One or two is noise; excusing a miss on noise hides skipped payments.
- Calculate the typical day from **median of hit_days** across past months, not a static config field. Salary lands on the last working day and shifts 29th/30th/31st depending on weekends.
- **Check statement end vs. typical day hard.** If the statement includes transactions on or after the typical day but the commitment is missing, mark it missing (red), not pending. Pending only when the statement objectively ends early.

### Example

Salary normally lands on the 30th. November statement runs Nov 15–30 (ends early that month). December statement runs Dec 15–31 (includes both the 30th and beyond). In November it is pending; in December, if salary is missing, it is a real miss.

## Privacy Before Pushing

When pushing the repo to GitHub, scan `data/` for tracked CSVs that contain other people's financial data:
- `data/review-queue.csv`: Lists merchant names (UPI handles with phone numbers like `7674894398@ybl`), amounts, account fragments.
- `data/offset-candidates.csv`: Group settlement matching; may list other people's names and amounts.

Both are intermediate work files — they should never be tracked or pushed. Add them to `.gitignore` before the first push, or de-identify and remove from history:

```bash
echo "data/review-queue.csv" >> .gitignore
echo "data/offset-candidates.csv" >> .gitignore
git rm --cached data/review-queue.csv data/offset-candidates.csv
git filter-repo --path data/review-queue.csv --path data/offset-candidates.csv --invert-paths
```

After filtering, the commits containing those files are rewritten and the refs are updated. Force-push only if the repo is new and no one has cloned it.
