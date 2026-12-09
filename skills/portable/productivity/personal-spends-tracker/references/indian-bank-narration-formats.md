# Indian Bank Narration Formats and Merchant Extraction

When parsing statements from Indian banks (HDFC, ICICI, SBI, Axis, Yes, CITI), the narration field follows predictable per-bank and per-transaction-type patterns. Merchant extraction must follow these patterns, not generic "longest chunk" heuristics.

## The Problem

A naive approach—splitting the narration on spaces and taking the longest word—produces garbage:

```
Narration: "Ybl7Eac75D93D1D43B7Bcf50 RAVI KUMAR SHARMA"
Naive extraction: "Ybl7Eac75D93D1D43B7Bcf50" (UPI reference, not a merchant)

Narration: "IMPS-{{YOUR_NAME}}-SBI0002653 Ref 123456789"
Naive extraction: "Ref" or "123456789" (reference, not merchant)
```

Correct extraction requires understanding each rail's structure.

## Major Rails and Their Narration Grammar

### UPI (Unified Payments Interface)

**Format:** `UPI/{uppercase-hex-reference}/{description}/{payee-handle}/{payer-handle}`

**Example:**
```
UPI/504A7E3B4F2C/RAVI KUMAR SHARMA/9876543210@okhdfcbank/9988776655@upi
```

**Merchant extraction:** Use the second slash-delimited field after the reference ("RAVI KUMAR SHARMA" in this case). If the handle is present, use anything **before** the `@` as the payee name.

**Edge case:** Self-transfers (to your own other account) appear as `UPI/REF/description/your-handle/your-handle` — both sides are you. Mark as internal transfer by checking if debit and credit accounts share the reference.

### IMPS (Immediate Payment Service)

**Format:** `IMPS-{payee-name}-{bank-code} Ref {reference}` or variations like `IMPS {reference} {payee}`

**Examples:**
```
IMPS-{{YOUR_NAME}}-SBI0002653 Ref 123456789
IMPS 987654 GANDHI MEDICAL CENTRE
IMPS-SBIN0000123-Ref 112233445566
```

**Merchant extraction:** The field between `IMPS-` and the bank code is the payee ("{{YOUR_NAME}}" in the first example). If bank code is absent, look for the merchant name after the reference number.

**Edge case:** IMPS to your own accounts list the beneficiary name as registered on your account (e.g., "{{YOUR_NAME}}-SBI0002653"). These are easy to spot because the payee matches your name **and** the debit/credit amounts match **and** the reference is shared.

### Debit Card and Credit Card Transactions

**Format varies by issuer:**

**HDFC Cards (POS):**
```
POS purchase at SWIGGY / INR 500.00
POS AMAZON KINDLE / USD 9.99
```
**Merchant:** Everything after "POS" and before the amount or currency indicator. Strip trailing slashes.

**ICICI Cards:**
```
Cardless EMI Purchase TATA MOTORS / INR 250,000
International purchase UBER BV NETHERLANDS / USD 20.00
```
**Merchant:** Token after the transaction type label ("TATA MOTORS", "UBER BV NETHERLANDS").

**SBI Aurum and Axis:**
```
Purchase-SWIGGY FOOD DELIVERY-500
Purchase-Amazon.in-INR 1200
```
**Merchant:** Strip "Purchase-" and trailing amount/currency.

### ACH / Bank Transfer (NEFT, RTGS)

**Format:** `{direction}-{beneficiary-name or account}-{reference or description}`

**Examples:**
```
NEFT-{{YOUR_NAME}}-SBI0000123 Ref 987654
RTGS to GOLDMAN SACHS INDIA / Ref ABC123XYZ
```

**Merchant:** The name between the direction and the account/reference.

### Card Bill Payment (Bill Aggregators: CRED, CheQ, etc.)

**Format:** `{rail}-PAID VIA {platform}` or direct to card issuer

**Examples (debits on savings account paying the bill):**
```
UPI-PAID VIA CRED
UPI-PAID VIA CHEQ
IMPS-PAID VIA ZETPAY / ZETPAYTECH / Ref 123456
```

**Merchant extraction for spend tracking:** These are **not** merchants; they are bill payments. Mark them as transfers (category: Transfer) and exclude from spend. The actual spend is on the credit card statement.

**Exception:** Do NOT treat these as transfers if using name-based rules (e.g., "ZETPAYTECH" as a transfer pattern). Use structural pairing instead: a debit and a credit on the same account with the same reference are pair-able, and both should be excluded together.

### Bounced Payments (Failed Transactions Reversed)

**Format:** Usually includes a reversal narration:

```
IMPS REVERSAL-INSUFFICIENT FUNDS / Original Ref 123456
UPI CANCELLED - DECLINED / Ref 789012
```

**Merchant extraction:** These should be excluded from spend (category: Transfer, or category: Administrative if you want to track them separately). They represent money that **did not move** — reversals exactly cancel the original debit.

**Pitfall:** If you import both the original failed debit and the reversal, you see two rows. They often have different narrations (one says "failed", one says "reversed") and might not match on debit/credit account pairs. Use the amount + date to spot and pair reversals manually, or add a reversals pattern to transfer_patterns_debit.

## Extraction Rules (Implementation)

For each transaction:

1. **Identify the rail type** by looking for keywords: "UPI", "IMPS", "POS", "NEFT", "RTGS", "CRED", "CHEQ", "Cardless EMI", etc.
2. **Apply the rail-specific extraction logic** from the patterns above.
3. **Strip common noise:** Bank codes ("SBI0002653"), reference numbers (anything matching `^[A-Z0-9]{6,}$` in isolation), amounts in the narration.
4. **Normalize:** Strip leading/trailing whitespace, collapse multiple spaces to one, lowercase for category matching (regex is case-insensitive anyway).
5. **Fallback:** If no clear merchant emerges (rare for legitimate transactions), mark as "Unknown" and add to the review queue.

## Testing Your Extraction

After updating the merchant extraction logic:

```bash
python3 - <<'PY'
import sys
sys.path.insert(0, "src")
from core import load_store

t = load_store()
merchants = {}
for txn in t:
    key = txn.merchant or "None"
    merchants[key] = merchants.get(key, 0) + 1

for m, count in sorted(merchants.items(), key=lambda x: -x[1])[:30]:
    print(f"{count:>4} {m}")
PY
```

If you see UPI references, bank codes, or obviously not-merchant strings in the top 30, the extraction logic needs refinement.

## Ambiguous Cases

**Your own name as the payee (IMPS/UPI to your own account):**
- The narration shows your name because that is the beneficiary name on file.
- Extraction will produce "{{YOUR_NAME}}" or similar.
- **Do not use a name-based transfer rule to exclude it.** Instead, check the debit and credit accounts: if both transactions share an IMPS/UPI reference and the amounts match, they are an internal transfer. Mark both as Transfer.

**Salary from your employer (a credit) vs. card-bill payment to an aggregator (a debit) sharing a similar name:**
- A credit on your savings account from {{EMPLOYER}} is income, not a transfer.
- A debit paying a card bill via a bill-aggregator app (CRED, CheQ, etc.) is a transfer, even if its name happens to resemble your employer's.
- Use direction-aware patterns: `transfer_patterns_debit: ["<aggregator-name>"]` and leave credit patterns (your employer's name) alone.

**SIPs from a broker (multiple debits to the same broker in one month):**
- The narration might be "ZERODHA SIP", "ICCL Debit", or a UPI to the broker's account.
- All are legitimate spend/investment, not transfers.
- **Do not exclude them.** Instead, create a recurring rule to track them: `expected_amount: 30000, merchant_pattern: "zerodha|iccl"`.
- If the broker also sends "SIP-related charges" or adjustment debits, they are real spend, not transfers.
