# SMS Ingest Design: Mailbox as Queue

When building hands-off SMS ingestion, the architecture choice is critical: webhook (HTTP endpoint on your machine) or mailbox queue (email forwarding).

## Why Mailbox, Not Webhook

A webhook requires:
- The laptop to be reachable (static IP, port forwarding, or a tunneling service like Tailscale).
- The laptop to be awake and listening.
- Retry logic on the phone if it fails (most SMS forwarders do not retry; messages are dropped).
- A process running 24/7 to receive POST requests.

A mailbox queue requires:
- The phone forwards SMS to a dedicated email address.
- The Mac polls that inbox on a schedule (every 30–60 min).
- Messages pile up safely while the Mac is off.
- No listening port, no port forwarding, no process staying alive.

**The mailbox is the queue.** This is the whole insight that makes it work on a machine that sleeps. IMAP is designed for offline clients: a client polls, downloads unseen messages, marks them seen, and disconnects. If the client crashes mid-import, the next poll finds the messages again. This is exactly what you need for a Mac that goes to sleep.

## Setup

### 1. Dedicated Mailbox or Label

Two options:

**Option A: Dedicated address** (recommended)
- Create `yourname.spends@gmail.com` (or any provider).
- Phone SMS forwarder sends to this address.
- Banks' email statement alerts go here too.
- The poller reads *everything* in this inbox, because by construction everything here is a transaction.
- If a filter fails or a bank changes sender, no personal email can reach the parser.

**Option B: Label on existing inbox** (less safe)
- Keep `yourname@gmail.com`.
- Add Gmail filters: `from:alerts@sbibank.com OR from:alerts@icicibank.com` → label `spends`.
- Phone SMS forwarder also tags `spends` (or goes to a filter rule).
- Poller reads only the `spends` label.
- If a filter misses something, the parser's scope grows. If a bank changes sender and the filter breaks, the poller goes silent (no one notices for a month).

Go with **Option A**. One signup, removes a whole class of failure.

### 2. Phone Setup

Android: Install an SMS forwarding app (e.g., **SMS Forwarder Net**, **Tasker + IFTTT**, or your carrier's built-in forward).

Configuration:
- **Forwarder target:** The dedicated mailbox address (e.g., `yourname.spends@example.com`).
- **Message format:** The default "body only" is fine — the app will send the SMS text as the message body.
- **Retry on failure:** Enable (depends on app). Some apps will re-send if the first attempt failed; others will not. Check the app's documentation.
- **Filter by sender:** Most apps let you filter by sender ID (e.g., forward only messages from `SBI`, `ICICI`, `HDFC`).
  - This avoids forwarding personal messages, OTPs, or marketing.
  - Sender IDs are usually uppercase 5–7 letter codes (SBI, HDFC, ICICI, AMZN, SWGY).
  - Configure one rule per bank, not one rule for "any message from a bank" — being explicit reduces noise.

**Critical:** The app must forward the **entire SMS body verbatim**. Do not let it truncate, reformat, or summarize — the parser needs the original text.

### 3. Parser Setup

The parser in `src/import_sms.py` reads an email, extracts the SMS from the body, and parses the transaction. Each bank's SMS has a different format; the parser needs a regex per sender.

**Example SMS from different banks:**

```
SBI Alert: Rs 425 debited from your SBI account (XXXXXXXXX) at SWIGGY INDIA PRIVATE LIMITED on 14 Nov 22:47. Ref: UPI/SBIXXXXX/202611142247

ICICI: Rs 2,500 spent on AMAZON.COM RETAIL on 14-11-2026 22:47:30 from your account ending in XXXX. Ref: UPI/USERNAME123/202611142247

HDFC: Rs 1,200 has been debited at BLINKIT LIMITED, Bangalore on 14-NOV-2026 22:47. Ref: 2026111422470123
```

Each issuer names the amount differently (`Rs`, `Rs.`, `₹`), the merchant differently (caps, lowercase, abbreviations), and the reference differently (UPI reference vs. transaction ID).

**Rule: write one parser per sender, and return `None` rather than guess.** When a new SMS arrives from a sender the parser does not recognize, log it as unparsed and move on. Do not try to be clever. When you have three examples from the same bank, write the regex.

See `references/bank-sms-formats.md` (to be written after real samples) for the extraction rules.

### 4. Email Integration

When the SMS-forwarding app sends an SMS to the mailbox, it arrives as an email. The IMAP poller (`src/import_email.py`) already exists for statement attachments; reuse it.

**Email from SMS forwarder:**
```
From: SM1 (sender ID) <sms@forwarder.app>  [or phone number, or carrier]
Subject: SMS from SBI
Body: Rs 425 debited from your SBI account...
```

The importer:
1. Reads all unseen emails from the inbox (or label).
2. For each email: check if it is an SMS (no attachment), or a statement (has PDF attachment).
3. If SMS: extract the body and pass to `parse_sms.py`.
4. If PDF: extract and pass to `import_pdf.py`.
5. Append transaction to store.
6. Mark email as seen (so next poll skips it).

This way, SMS and statements flow through the same pipeline, deduplicated by the same `txn_id`.

## SMS Rows Are Provisional

This is the trap that sinks naive SMS ingest:

**A card swipe SMS and the statement row weeks later are the SAME transaction.** If both are imported naively, every card charge is counted twice in the store. This is the same silent-double-counting failure we fixed twice in this project, except here it hits *every row*, not a subset.

**Solution: SMS rows are provisional and ephemeral.**

1. SMS transactions are tagged:
   ```json
   {
     "source": "sms",
     "provisional": true,
     "txn_id": "<hash of account+date+amount+narration>"
   }
   ```

2. When a statement is imported for an account and month window, the importer:
   ```
   # Before importing statement rows:
   DELETE all rows where account == this_account AND month(date) == this_month AND provisional == true
   
   # Then import statement rows as normal:
   INSERT statement rows
   ```

3. **Never merge.** Attempting to pair an SMS to its statement row on amount+date is wrong: a day with two equal charges will mispair, and the amounts can differ (SMS is rounded, statement is exact). Structural pairing by reference number only fires when both statements print the reference, which is not every transaction. So do not pair at all — delete the SMS window, insert the statements. Statements are the source of truth.

4. **Never edit SMS rows into permanent status.** The whole guarantee rests on SMS rows being disposable. If you allow a user to edit an SMS row to `provisional: false`, that row will never be deleted by the statement import, and you have double-counting again.

5. **Dashboard shows provisional spend distinctly.** The KPI cards and category breakdown note which transactions are provisional (current month estimate) vs. settled (from statements). This lets the user understand that September's ₹4.88L includes a live estimate of the current cycle's spend, not settled history.

## Second Trap: Not Every SMS Is Spend

Bank SMS includes:
- Transaction alerts: "Rs 425 debited at Swiggy" ✓ (spend)
- OTPs: "Your OTP is 123456" ✗ (not spend, no amount)
- Balance updates: "Available balance: ₹1,23,456" ✗ (not spend)
- Offers: "Earn 5% cashback on grocery" ✗ (not spend)
- Failed transactions: "Your payment failed" ✗ (not spend, amount is not debited)
- Credit alerts: "Salary credited: Rs 2,07,000" ✓ (income, but direction = credit)
- Card bill payment: "Your credit card bill payment of Rs 15,000" ✓ (debit, but is_transfer)

Parsing requires **explicit debit phrasing per issuer.** Do not parse any line with a rupee figure as a transaction. Match specific patterns:
- SBI: `"spent on"`
- ICICI: `"debited for"`, `"spent on"`
- HDFC: `"has been debited"`

Anything that does not match goes to a review queue, not the store. An unparsed SMS is a gap (maybe it is a new format from a bank); a mis-parsed one is a wrong number that silently appears in the totals.

**Also: transfers.** A card bill payment SMS is a debit, but it should be excluded from spend. The existing transfer-detection rules (merchant pattern like `"card payment"`or `"payment due"`) run on SMS rows too. Direct them properly: a `"direction": "debit"` on a card-payment rule ensures it catches the bill payment SMS but not a salary credit from your employer or an "RBI" account.

## Idempotency

The poller must be idempotent: running it twice (or crashing mid-run and restarting) must not change the store.

**IMAP level:**
- After importing an email, mark it as seen (`\Seen` flag in IMAP).
- Next poll skips seen messages.
- If a crash happens before the mark, the next poll re-imports — this is fine; dedupe on `Message-ID` (email headers) detects the duplicate and skips it.

**Parsed transaction level:**
- `txn_id` is a hash of account + date + amount + narration.
- If the same SMS is parsed twice, `txn_id` is identical, and append-with-dedupe skips the duplicate.

**Store level:**
- The store is append-only with dedupe. Writing the same transaction twice results in exactly one entry.
- `build.py` re-enriches the store, so a config change (e.g., a new transfer pattern) does not require re-importing — just rerun build.

## Fallback for Dropped SMS

Some carriers drop SMS. If the phone's forwarder never sent it, or the email never arrived, the transaction is missing from both SMS and (if on a credit card) the statement. The statement is the reconciliation backstop — SMS is what makes the chart *near*-real-time, not *actually* real-time.

After the statement arrives (a few weeks later), the gap is filled. For a credit card transaction SMS that never arrives:
- During the month: the transaction is missing from SMS, the dashboard shows a slightly-lower estimate for the cycle.
- When the statement arrives: the transaction appears in the statement import, the dashboard fills in the gap.

This is acceptable because statements are the source of truth anyway.

## Logging and Debugging

The poller is run by launchd (or cron) and has no interactive console. It must log:
- Timestamp, transaction count, new spend total (success case).
- Any parse errors: "Unparsed SMS from SBI" with the raw body (so you can write the rule).
- IMAP connection errors (so you know if email polling broke).
- Crash tracebacks (so you can debug).

Log to `/tmp/spends-ingest.log` or similar. Check it weekly. If unparsed SMS from a new issuer appear, you need a new parser rule. If IMAP errors appear, the App Password may have been revoked (refresh it).

## When Not to Use This Design

- **If you have a static always-on server** (a NAS, a Raspberry Pi, a cloud VM), a webhook is simpler. You can POST directly and use stricter deduplication (the webhook itself queues and ACKs).
- **If your phone does not support SMS forwarding** (some corporate phones, some carriers), you may be limited to statements only. SMS forwarding is a feature, not built-in, and not all apps are available in all regions.
- **If the dedicated mailbox account is not practical**, use the label approach (Option B), but test it weekly to ensure filters are working.
