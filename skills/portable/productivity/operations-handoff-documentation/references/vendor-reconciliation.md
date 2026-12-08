# Vendor reconciliation and billing disputes

When a vendor sends an invoice, the first step is always reconciliation: does the invoiced volume match what your datamart shows? This is where most of the money lives, and most disputes occur.

## Reconciliation sequence

### 1. Volume match

Ask the vendor: how many leads did you dial, how many connected, how many talk-time calls, how many seconds total connected?

Compare to your datamart:
- **Leads attempted:** from the dial records (dialer-platform exports, vendor reporting, etc.)
- **Connected (or "successful connects"):** calls with `call_status = 'completed'` and talk time > 0.
- **Connected minutes:** sum of call duration.
- **Pulses billed:** their own count — if they bill per 30-second pulse, this is `ceil(talk_time_seconds / 30)` per call.

If the vendor's "leads dialled" does not match your table's row count, that is the first question: who is missing what? Do not move to billing reconciliation until this is closed.

### 2. Know their billing model

A vendor could bill on:
- **Cost per call attempted** (old call-centre model; rare now).
- **Cost per connect** (call must connect and have talk time).
- **Cost per pulse** (connected call duration, rounded up to N-second intervals).
- **Cost per seat per month** (seat-based vendor model) — fixed regardless of volume.
- **Hybrid** — base + variable (a seat fee plus per-pulse charges).

Write down their exact model, including:
- Minimum and maximum per-call or per-pulse charges (some vendors have floors).
- Rounding rule (do they round up? down? to nearest?).
- Exclusions (calls under 3 seconds, test calls, internal training calls).

**Example (Oct 2026, one vendor):** Rs 1.95 per 30-second pulse for the 1-100k connected minutes slab. The invoice showed 651,538 pulses; the datamart's billable-pulses column showed 651,013. Rs 1,024 difference. Neither was wrong, but the question "which column does the invoice use" must be answered before accepting the invoice.

### 3. Reconstruct the invoice line-by-line from your datamart

For each invoice period:

```sql
SELECT date_trunc('day', call_timestamp) day,
       count(*) dials,
       count(case when call_status = 'completed' then 1 end) connects,
       sum(call_duration_seconds) total_secs,
       sum(ceil(call_duration_seconds::float / 30)) pulses_at_30s
FROM [vendor call table]
WHERE call_timestamp >= [invoice start] AND call_timestamp < [invoice end]
GROUP BY 1 ORDER BY 1
```

Total the daily rows to get invoice-period figures. Compare to the invoice line by line. If your total is 651,013 pulses and the invoice says 651,538:

- **Possibility 1:** You are truncating to your warehouse write time, not the actual call event time. Some datamarts batch-load call records 2–6 hours late.
- **Possibility 2:** The vendor's raw call log and their pipeline have a discrepancy (e.g. some calls are retracted during the day).
- **Possibility 3:** One of you is using a different rounding rule.

**Always state which column you used and when it was last updated.** "Our figure is from the billable-pulses column as of 8am IST on [invoice date + 1], which may not capture same-day calls arriving after 6pm. The invoice was sent 3 days after the period closed, so late-arriving calls could explain the difference."

### 4. Chase the differences with the vendor

If your sum is 651,013 and theirs is 651,538 (difference of 525 pulses ≈ Rs 1,024), **send them your query and ask them to reconcile line by line.** Do not accept "our system shows 651,538, yours is wrong."

Common reasons for a difference:
- They count test calls, training calls, or internal troubleshooting calls that you exclude.
- They bill every attempted call; you only bill completed calls.
- They are billing on a different rounding rule (e.g. 1-30s = 1 pulse, not `ceil(secs/30)`).
- One of you is using a different timezone (IST is +05:30; if their system is UTC, a call at 23:35 IST is next-day UTC).
- They backfill or retract calls during the month, moving them between billing periods.

**Red flags:**
- Difference > 2% of invoiced amount: do not pay until resolved.
- Cannot get a line-by-line breakdown: do not pay.
- Vendor says "our system is authoritative": escalate to legal/procurement.

### 5. Payment terms and disputes

Most vendor contracts say something like:
- "Invoice due on 30 days from receipt of undisputed invoice."
- "Disputes must be raised within 7 working days of invoice receipt."
- "Undisputed amount must be paid; disputed amount may be withheld until resolution."

**Key:** an "undisputed" invoice is one you have confirmed and paid before. The first invoice is always disputed until reconciled. Do not let a vendor claim it is undisputed if you have not checked it.

**Example addition (Oct 2026, new vendor):** "Disputes must be raised within one working week from the date of invoice issuance and resolved by both parties within the same period." This is too tight on a 30-seat invoice (you have 5 days to notice a discrepancy in login-hour data, raise it, and have both sides agree on a fix). Flag it in Section 7 (open loops) of the handoff and do not accept it without a legal review.

### 6. Document everything

Keep a reconciliation log per vendor per month:

```
Vendor A October 2026 invoice:
- Invoice date: 1 Nov
- Period: 1-31 Oct
- Invoiced: 651,538 pulses
- Datamart total: 651,013 pulses (billable-pulses column, last updated 7 Nov 06:00 IST)
- Difference: 525 pulses (Rs 1,024)
- Reason: Unclear; asked vendor 7 Nov. Response [[pending]]
- Action: Hold Rs 1,024 pending reconciliation (Cl. 3(b), payment 30 days from undisputed receipt)
```

This log is your receipts ledger. When auditors or the CFO ask "why was this paid?" or "why was this withheld?", you have the trail.

### 7. When you cannot reconcile

If 2+ invoices pass without you understanding the billing basis, escalate to procurement or finance. It means:
- The datamart does not cover the vendor's scope.
- The vendor's reporting is not trustworthy.
- You need a new data source or a new vendor.

For Vendor A in Oct 2026, the September slab status (whether they billed the 1-100k floor or ran free) was never confirmed because September connected minutes (~53.6k) fell below the floor. That **unresolved question is worth about Rs 95k** (the difference between free and 1.95/pulse at 53.6k pulses). Get clarity before the next invoice.
