# Travel Reconciliation: Bank Statements + Booking Confirmations → Net Cost

A multi-person trip generates multiple transactions scattered across time and accounts. The tracker alone cannot resolve what you paid vs. what was shared. Booking confirmations (hotel receipts, flight records) are the other data source; together they establish the ground truth cost, then reimbursements net out what friends paid you back.

## The Problem

You book four tickets for a concert on your card at ₹1,06,405 on 3 Jun. Two are for you and your spouse; two are for friends who will settle up later. Your tracker sees:

1. ₹1,06,405 debit on your HDFC card on 3 Jun → categorized Entertainment.
2. Months later, ₹73,479 credit on your savings account from a friend's PhonePe transfer on 23 Sep → shows as income or transfer, not netted off Entertainment.

**Result:** The Entertainment category overstates spend by ₹73,479 (or ₹36,740 per ticket for the two you need to fund). And the two separate transactions (one in June, one in September) are never linked, so the reconciliation is invisible.

## The Solution: Three Inputs

### Input 1: Bank Statements (April – November)

All transactions are in the tracker. For this concert:

```
2026-06-03  ₹106,404.66  HDFC Diners    Ticketmaster Singapore   Entertainment  EMI MAKEMYTRIP
2026-09-23  ₹73,479      ICICI Savings  UPI/{{relative_name}}/ICICI Ba   [income/transfer]
```

The first row is your debit (all 1,392 SGD tickets on one card). The second is the credit — but without the booking confirmation, it is ambiguous (gift? salary? settlement?).

### Input 2: Booking Confirmations (Screenshots or Email Receipts)

Your booking email says:

```
BTS Permission to Dance On Stage – Singapore
Date: 6 Dec 2025
Venue: Singapore Indoor Stadium

Ticket 1: YOUR NAME
Ticket 2: YOUR SPOUSE
Ticket 3: FRIEND A
Ticket 4: FRIEND B

Total: SGD 1,392 (₹106,405 INR)
Payment: HDFC Diners ending in 7718
```

And a settlement spreadsheet says:

```
| Expense | Amount | Payer | Your Cost | Friend A | Friend B | Status |
|---------|--------|-------|-----------|----------|----------|--------|
| Tickets | ₹106k  | You   | ₹53.2k    | ₹26.6k   | ₹26.6k   | Owed to you: ₹53.2k |
| Hotels  | ₹127k  | You   | ₹63.5k    | —        | —        | GG pays half |
```

This clarifies:
- You paid ₹106.4k for all four tickets, but only ₹53.2k is your share.
- You also paid ₹127k for hotels, your share ₹63.5k.
- Friends owe you ₹53.2k + ₹63.5k = ₹116.7k total.
- But the settlement credit is only ₹73.5k — the other ₹43.2k was paid separately (or is outstanding).

### Input 3: Reimbursements Config

Now you configure the tracker:

```json
{
  "label": "Singapore trip - group settlement",
  "pattern": "{{relative_name}}",
  "account": "icici_savings",
  "min_amount": 73000,
  "max_amount": 74000,
  "date_from": "2026-09-01",
  "date_to": "2026-09-30",
  "offsets_split": [
    {"category": "Travel", "amount": 39948.16},
    {"category": "Entertainment", "amount": 33530.84}
  ],
  "note": "Net settle-up for the whole trip (hotels + concert)..."
}
```

The split is proportional to what you actually paid:
- Hotels: ₹1,26,769 of your total ₹2,33,174 = 54.37% → offset ₹39,948 from the ₹73,479 settlement.
- Concert: ₹1,06,405 of your total ₹2,33,174 = 45.63% → offset ₹33,531.

The sum (₹39,948 + ₹33,531 = ₹73,479) matches the settlement credit exactly.

## Workflow

### Step 1: Gather All Statements

Import the month of the trip and the month(s) when settlements arrived:

```bash
python3 src/import_pdf.py data/raw/*.pdf
python3 src/build.py
```

Scan the dashboard for the category (Entertainment, Travel) and note the gross amount. For the concert, you see ₹1,06,405 (or ₹1,15,603 if other entertainment spend is present).

### Step 2: Find the Booking Confirmation

Search your email or phone notes for the booking receipt:

- **Flight:** MakeMyTrip / Goibibo / airline email with ticket reference and total cost.
- **Hotel:** Booking.com / OYO / property email with guest names and total cost.
- **Concert / events:** Ticketmaster / Bookmyshow confirmation.

Extract: **Who paid, how much, what breakdown (total for how many people)?**

### Step 3: Find the Settlement

Ask the other attendees or check your payment history (PhonePe, UPI, bank transfer) for when they settled:

- Date of settlement (month + day).
- Amount (exact, or ranges if split in multiple transfers).
- Payer name (how they appear in your bank statement narration).

If settlement has not arrived yet, note that the original charge is temporary: when the settlement comes, you will reimbursement it retroactively and the net spend will correct.

### Step 4: Build the Trip Sheet

Your own spreadsheet:

```
| Item                  | Amount | Payer | Notes |
|-----------------------|--------|-------|---------|
| Hotel Classic by Venue| ₹54.3k | You   | Confirm confirmation ref in MakeMyTrip email |
| Hotel Lavendar        | ₹72.5k | You   | Confirm confirmation ref |
| Concert tickets       | ₹106k  | You   | 4 tickets; 2 for friends |
| Flight SIN→BLR        | ₹86.2k | Friend A | Not your expense, verify in booking |
| **Trip total**        | ₹319k  | - | 4 people |
| **Your share**        | ₹160k  | - | 50% = you + spouse |
| **Friends owe you**   | ₹159k  | - | ₹106k (concert) + ₹53k (hotel share) |
```

**Pitfall:** Check that the amounts match your bank statements:
- MakeMyTrip booking shows ₹47.7k EMI charges (the hotel was ₹54.3k with interest).
- Confirm reference numbers match (Booking ref 0019 = HDFC payment ref 0019).
- Account for forex markup and GST (international transactions cost more).

### Step 5: Reconcile Settlement

If friends paid ₹73.5k, but they owe you ₹159k:

- **Is it a partial payment?** Ask whether the rest comes later (outstanding on your trip sheet).
- **Did they pay someone else directly?** E.g., Friend A booked the flight themselves (₹86k direct); you did not pay, so you don't need to settle that.
- **Did you overpay?** E.g., you covered everyone's share, but Friend B has not settled; the tracker shows gross spend until Friend B pays you back.

For the Singapore trip: the settlement (₹73.5k) is partial or covers only part of the trip. Verify in the spreadsheet which expenses are covered:
- Concert: ₹106k for 4 people, you paid all. Two friends owed ₹53.2k. If settlement is ₹73.5k, it covers concert (₹53.2k) and part of hotel (₹20.3k of the ₹53.5k owed from Friend A).

### Step 6: Calculate Proportional Offsets

Once you know what the settlement covers, allocate it to categories:

```python
trip_costs = {
  "Travel": 54_278 + 72_491,      # Two hotels
  "Entertainment": 106_404.66     # Concert
}
total_trip_cost = sum(trip_costs.values())  # ₹233,173.66

settlement_amount = 73_479

for category, cost in trip_costs.items():
    share = cost / total_trip_cost
    offset = settlement_amount * share
    print(f"{category}: {cost:,.0f} ({share:.2%}) → offset {offset:,.2f}")
```

**Output:**
```
Travel: 126,769 (54.37%) → offset 39,948.16
Entertainment: 106,405 (45.63%) → offset 33,530.84
```

These offsets go into `config/reimbursements.json` as the `offsets_split` array.

### Step 7: Configure and Verify

Add the reimbursement to config:

```json
{
  "label": "Singapore trip - group settlement",
  "pattern": "{{relative_name}}",  // Match the settlement credit narration
  "account": "icici_savings",
  "min_amount": 73000,
  "max_amount": 74000,
  "date_from": "2026-09-01",
  "date_to": "2026-09-30",
  "offsets_split": [
    {"category": "Travel", "amount": 39948.16},
    {"category": "Entertainment", "amount": 33530.84}
  ],
  "note": "... (the detailed explanation)"
}
```

Rerun the build:

```bash
python3 src/build.py && open dashboard/index.html
```

Verify the dashboard:
- **Travel category:** Gross ₹421k → Reimbursed ₹39.9k → Net ₹381k.
- **Entertainment category:** Gross ₹115k → Reimbursed ₹33.5k → Net ₹82k.
- **Transactions table:** The settlement credit (₹73,479, 23 Sep) now has `reimbursement: true` and is hidden from the transactions list (or marked with a label).

## Common Scenarios

### Scenario 1: Settlement Arrives Before Statements

Friend A pays you back on 10 Sep, but you don't import September statements until 15 Oct. The tracker does not match them yet. Once you import September statements, the reimbursement config triggers and nets the credit off the June charges retroactively. All historical categories re-balance.

### Scenario 2: Partial Settlement

Trip costs ₹319k, your share ₹160k, friends owe ₹159k, but they only pay ₹80k in Sep and ₹40k in Dec. You configure two reimbursements:

```json
[
  {
    "label": "Singapore trip - first settlement (Sep)",
    "min_amount": 80000,
    "date_from": "2026-09-01",
    "offsets_split": [...proportional split...]
  },
  {
    "label": "Singapore trip - final settlement (Dec)",
    "min_amount": 40000,
    "date_from": "2026-12-01",
    "offsets_split": [...proportional split...]
  }
]
```

The dashboard now shows a net that gradually improves as settlements arrive.

### Scenario 3: Multi-Month Trip

You spend in June (flights), July (hotels), and August (dining). Settlement arrives in October. The reimbursement has one amount (₹150k from all three months' debits) but spreads across three categories (Travel for flights, Travel again for hotels, Food & Dining). Use `offsets_split` to allocate:

```json
{
  "offsets_split": [
    {"category": "Travel", "amount": 95_000},
    {"category": "Food & Dining", "amount": 55_000}
  ]
}
```

## Pitfalls

**Missing booking confirmation.** If you have the bank charge but no booking email, you cannot verify what was purchased, how many people, or what their shares are. The tracker shows ₹106k spent, but without the confirmation, the split is a guess. Ask the friend or search your email archive before configuring the reimbursement.

**Arithmetic mismatch.** You think the trip cost ₹300k and friends owe ₹150k, but the settlement is only ₹100k. Before configuring, verify:
1. Did friends pay the rest separately (direct to the hotel / airline)?
2. Is the ₹100k a partial payment with more coming?
3. Did you miscount the trip cost (e.g., flight was paid by someone else directly)?

Configure only what you have verified. Leave outstanding amounts unpaid (do not force-balance with a guess) so you notice them on the next reconciliation.

**Settlement lag.** If settlement arrives 3+ months after the original charge, do not rely on same-month matching. Use `min_amount`, `max_amount`, and `date_from`/`date_to` to isolate the one settlement and link it to the original charge across time. Amount bounds are critical: a ₹73.5k settlement from a family member who regularly sends you transfers will be ambiguous without a date window and amount bounds.

**Category split is guesswork without a trip sheet.** If you have ₹200k of travel spend in July and a ₹100k settlement in September, how much is hotels vs. flights? Without the booking confirmation, the proportional split is a guess. Always extract the trip sheet first. The benefit of the split is precision; without it, you might as well net the whole amount off one category.
