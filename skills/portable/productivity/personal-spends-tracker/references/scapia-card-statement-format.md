# Scapia Federal Card Statement Format

## Structure

Scapia card statements print transactions in a simple row format:

```
20-07-2026 · 22:06 Jones The Grocer          ₹160.00
04-03-2026 · 18:19 Grab                 Refund +₹14.44
01-08-2026 · 16:23 Bill payment        Payment +₹160.00
```

**Structure:** `DD-MM-YYYY · HH:MM MERCHANT [MARKER] [±]₹AMOUNT`

Where:
- **DD-MM-YYYY · HH:MM** — Date and time (local, not UTC). This timestamp is the key distinguishing feature — see the pitfall below.
- **MERCHANT** — Everything between the time and the marker/amount. Multiple spaces collapse to one. Merchant names can span into the next line if wrapped.
- **MARKER** (optional) — Either `Refund` or `Payment` tag printed before the amount. Indicates a credit.
- **±₹AMOUNT** — A leading `+` or the Refund/Payment marker indicates a credit; no marker = debit.

## Statement Structure

The PDF has two pages:

1. **Page 1: Summary and account details**
   - Account holders and billing cycle date range (e.g., "25 Jun 2026 - 24 Jul 2026").
   - Account summary: Previous balance, Payments, Transactions total, Fees, New balance.
   - Account limits and rewards (Scapia Coins).
   - Legal disclosures and fee table.

2. **Page 2: Transactions**
   - Section header: "Your Transactions"
   - Transaction rows in the format above.
   - (Optional) Fine print: another copy of legal disclosures.

## Reconciliation

The summary box on page 1 lists:
```
Transactions          +₹19,407.02     (debits)
Payments and refunds  -₹28.88          (credits, shown as minus)
Cash withdrawal       +₹0.00
Fees and interest     +₹0.00
New balance           ₹160.00
```

**Pitfall:** Credits are shown with a **minus sign** in the summary. When parsing, treat "Payments and refunds -₹28.88" as a credit total of ₹28.88, not ₹-28.88. The parser should reconcile parsed transaction debits against "Transactions +X" and parsed credits against "Payments and refunds X" (ignoring the sign on the summary line).

## Critical Pitfall: Phantom Interest Charges in Fine Print

**Scapia prints a worked example of interest charges in its fine-print legal section:**

```

a) Interest on ₹10,000 for 30 days (from Jan 14 to Feb 12)     357.53
b) Interest on ₹2500 for 3 days (from Feb 13 to Feb 15)          6.16
c) Interest on ₹4000 for 5 days (from Feb 10 to Feb 14)         24.66
Total Amount Payable on due date Mar 3 2023 (Principal ...)   7,666.26
```

These are **NOT transactions**. They are an illustrative breakdown of how interest would be calculated if you carried a balance. Naive extraction ("find all rupee amounts in the PDF") would invent a ₹357.53, ₹6.16, and ₹24.66 phantom spend on every statement.

**Prevention:** The Scapia format has a clear distinguishing feature: transaction rows begin with `DD-MM-YYYY · HH:MM`. The fine-print example has no timestamp. **Requiring the date-and-time prefix in your regex filter keeps the examples out perfectly.** A looser approach (searching for currency amounts anywhere in the text) will silently add phantom spend to every month.

## Known Statement Variations

### Empty Statements

If a billing cycle has no transactions, the "Your Transactions" section is empty:

```
Your Transactions

(blank)
```

The parser returns 0 rows. The summary box will show `Transactions +₹0.00` (matches parsed rows). **This is not an error** — some months truly have zero spend (e.g., if you did not use the card).

### Multiple Statement Pages

If transactions run to multiple pages, each page has "Your Transactions" and its own copy of fine print. When extracting, you only need to match rows within the "Your Transactions" section (and ignore duplication if pdftotext repeats text across page breaks).

## Extraction Logic (Implementation Notes)

```python
import re

SCAPA_ROW = re.compile(
    r"^\s*(\d{2}-\d{2}-\d{4})\s*·\s*\d{2}:\d{2}\s+"   # 20-07-2026 · 22:06
    r"(.+?)\s{2,}"                                     # merchant (greedy until 2+ spaces)
    r"(?:(Refund|Payment)\s+)?"                        # optional credit marker
    r"(\+)?₹\s*([\d,]+(?:\.\d{2})?)\s*$"               # amount: +₹14.44 or ₹160.00
)

for line in text.splitlines():
    m = SCAPIA_ROW.match(line.rstrip())
    if not m:
        continue
    date = m.group(1)          # "20-07-2026"
    merchant = m.group(2)      # "Jones The Grocer"
    marker = m.group(3)        # "Refund" or "Payment" or None
    plus = m.group(4)          # "+" or None
    amount = m.group(5)        # "160.00" or "14.44"
    
    # Direction: credit if plus sign or Refund/Payment tag present
    direction = "credit" if (plus or marker) else "debit"
```

**Note:** The regex requires `\s{2,}` (two or more spaces) to separate merchant from marker/amount. This ensures wrapped merchant names (continuing to the next line with leading spaces) do not confuse the parser.
