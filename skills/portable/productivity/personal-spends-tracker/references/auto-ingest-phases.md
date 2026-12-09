# Auto-Ingest and Continuous Update Phases

Eventually, the tracker moves from "monthly import PDF" to "near real-time via SMS and email". This document outlines the planned architecture.

## Phase 2: Email Statements (IMAP)

**Not yet built. Planned: `src/import_email.py`**

Many banks email statements automatically. An App Password (not OAuth) allows long-lived, credential-free polling:

### Setup

```bash
# 1. Generate an App Password (Google Account Settings → Security)
#    This does not expire and requires no Google Cloud project.

# 2. Save it (gitignored, never committed):
echo '{"email": "yourname@gmail.com", "app_password": "xxxx xxxx xxxx xxxx"}' > secrets/email.json
chmod 600 secrets/email.json

# 3. Configure which banks email to which addresses:
echo '{
  "hdfc_savings": {"from": "alerts@hdfcbank.com", "subject": "Statement"},
  "icici_savings": {"from": "alerts@icicibank.com", "subject": "e-Statement"}
}' > config/email_sources.json
```

### Workflow

```bash
# Poll Gmail, extract PDF attachments, import:
python3 src/import_email.py

# This will:
# - Connect via IMAP using the App Password
# - Search for statements from configured senders
# - Extract attachments into data/raw/
# - Run import_pdf.py on them
# - Mark emails as processed (to avoid re-importing)
# - Output the transaction count and new spend total
```

### Why App Password, not OAuth

OAuth tokens expire and require re-authentication. An App Password is deliberately permanent and does not rotate, making it suitable for cron jobs. It is also bank-specific to Gmail, not your general Google account.

### Pitfall

If the app password is leaked, an attacker can read your email statements. Keep `secrets/email.json` out of version control (it is gitignored by default). On a shared machine, consider using system keychain integration instead (future work).

## Phase 3: SMS Alerts (Scheduled Backup, Not Webhook)

**Not yet built. Planned: `src/import_sms.py`**

Banks send SMS alerts within seconds of a transaction. Example:

```
Swiggy: Rs 425 debited from your account ending in XXXX at Swiggy Limited on 14-11-2026 22:47
Ref: UPI/USERNAME123/202611142247
```

Problem: SMS is lossy (carriers drop some), amounts are rounded, and building a custom forwarder (sideloading on Android) is maintenance burden.

### Architecture: Phone → Scheduled Backup → Mailbox → Mac

**Why NOT build a custom per-message forwarder:**

- **No publish-path.** Google restricts SMS permissions on Play Store to the device's default SMS handler only. A purpose-built forwarder cannot be published; it must be sideloaded and resigned whenever you rebuild it — a machine maintenance tax for replicating what existing apps already do.
- **Idempotency.** A scheduled full backup is idempotent: missed run? Next backup contains the messages. Duplicate run? De-duping by message-id makes it a no-op. A per-message forwarder needs delivery guarantees the phone cannot give.
- **Verbatim XML.** Per-message forwarders reformat, prepend headers, truncate — exactly what breaks per-issuer regex. A backup exports the message body as-is in structured XML.
- **Self-healing gaps.** A week offline, then the backup still contains those messages. A dropped forward is gone permanently.

### Setup (Android S22 Ultra)

**Phone side:**

1. **Install SMS Backup & Restore** (SyncTech, `com.riteshsahu.SMSBackupRestore`) from Play Store.
   - Verify publisher says SyncTech Pty Ltd before installing; there are copycat apps.
   - It will request SMS and possibly Contacts permissions. Grant SMS; **deny Contacts** (we only need messages, not names).
   - It does NOT need to be your default SMS app.

2. **Configure the backup:**
   - Tap *Set up a backup*.
   - Messages: ON. Call logs: OFF. Deselect MMS if separate.
   - Look for *Select conversations* (sometimes under Advanced Options). Turn it on and pick **only bank senders** — `HDFCBK`, `SBICRD`, `ICICIB`, `AxisBk`, `YESBNK`, `SCAPIA`/`FEDBNK`. This keeps personal conversations and OTPs out of the file entirely.
   - Upload location: **local / phone storage only**. No Google Drive, Dropbox, email. The app never needs network access this way.
   - Skip scheduling for now (we're doing a one-time dump to write the parsers).
   - Tap *Back up now*. It writes to `/storage/emulated/0/SMSBackupRestore/` and shows the path when done.

3. **Get the file to the Mac:**
   - **Option A (offline, preferred):** Install **OpenMTP** (free, open source, `openmtp.ganeshrvel.com`). Connect the phone via USB, swipe down and set USB mode to **File Transfer / MTP**, then drag the XML across in OpenMTP.
   - **Option B (if OpenMTP is a hassle):** Upload the XML to your own Google Drive from the phone and download on the Mac. Since you filtered to bank messages only, the file is safe on your own storage.

4. **Move to the repo:**
   ```bash
   mkdir -p ~/Projects/personal-spends-tracker/data/sms
   mv ~/Downloads/SMSBackupRestore_*.xml ~/Projects/personal-spends-tracker/data/sms/
   
   # Sanity-check it landed:
   ls -lh data/sms/*.xml
   grep -c "<sms " data/sms/*.xml          # message count
   ```

### Parsing

Indian bank SMS alerts follow a pattern:

```
<BANK>: Rs <AMOUNT> [debited|credited] from account ending in <ACCOUNT> at <MERCHANT> on <DATE> <TIME>
Ref: <UPI|NEFT|IMPS>/<REFERENCE>
```

Example:
```
ICICI: Rs 2,500 debited from your account ending in 0123 at AMAZON.COM RETAIL at 14-11-2026 22:47
Ref: UPI/USERNAME123/202611142247
```

The importer regex-extracts: amount, direction, merchant, date/time, reference.

**Bank SMS is mostly not spend.** OTPs, balance updates, promos, failed-payment notices, and credit alerts all carry rupee figures. Parsing requires **explicit debit phrasing per issuer** (`spent on`, `debited for`, `has been debited`), not just any rupee figure. Unparsed messages go to a review file (gaps, not wrong data); mis-parsed ones silently add false spend.

**SMS amounts are lossy:** ₹2,499.50 becomes "Rs 2,500" in the alert. Statements are the reconciliation backstop; SMS makes the dashboard live within hours but not accurate to the rupee.

**SMS includes transfers:** A card-bill-payment alert is a debit but should be excluded like any other transfer. The existing transfer-detection rules run on SMS rows.

### Pitfall

SMS is **not the source of truth**. Amounts are rounded (₹2,499.50 becomes "Rs 2500"), and some transactions are missed. Monthly statements are still the reconciliation backstop. SMS makes the dashboard live-ish (same-day estimates), but a final monthly import remains necessary.

### Why not just email statements?

Email statements arrive once per month (or quarter for some banks). SMS arrives within seconds of each transaction, making the dashboard near-live. The trade-off:
- SMS is immediate but lossy (some alerts are dropped by carriers).
- Statements are complete but delayed (1–2 weeks after month-end).

Combining both: SMS populates the dashboard for the current month, then the statement import (a few weeks later) reconciles and fills in any gaps.

## Phase 4: Scheduled (launchd / Cron)

**Not yet built. Planned: scheduled email + SMS ingest**

Once email and SMS ingest work, you can automate the pipeline:

### Recurring backup on phone

Once the initial parsers are written, configure SMS Backup & Restore for **daily scheduled backup** (same config as above, but tap *Schedule* instead of *Back up now*). Keep the latest 3–5 backups; older ones are deleted automatically. The backups pile up in Google Drive (or wherever you chose); the Mac polls Drive or checks the label periodically.

### macOS (launchd)

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.yourname.spends-ingest</string>
    <key>ProgramArguments</key>
    <array>
        <string>/bin/bash</string>
        <string>-c</string>
        <string>cd ~/Projects/personal-spends-tracker && python3 src/import_email.py && python3 src/import_sms.py && python3 src/build.py</string>
    </array>
    <key>StartInterval</key>
    <integer>3600</integer> <!-- Every hour -->
    <key>StandardOutPath</key>
    <string>/tmp/spends-ingest.log</string>
    <key>StandardErrorPath</key>
    <string>/tmp/spends-ingest.err</string>
</dict>
</plist>
```

Place this in `~/Library/LaunchAgents/com.yourname.spends-ingest.plist` and run:

```bash
launchctl load ~/Library/LaunchAgents/com.yourname.spends-ingest.plist
```

The job will run every hour, import new emails and SMS, rebuild the dashboard, and log to `/tmp/spends-ingest.log`.

### Linux (cron)

```bash
# Add to crontab:
0 * * * * cd ~/Projects/personal-spends-tracker && python3 src/import_email.py && python3 src/import_sms.py && python3 src/build.py >> /tmp/spends-ingest.log 2>&1
```

This runs every hour at the top of the hour.

### Pitfall

Do not run the ingest too frequently. If email or SMS polling fails (network issue, authentication expired), you will get thousands of error log entries. Start with hourly (3600 seconds / 0 * * * *) and only move to 15-minute intervals once you have confidence the pipeline is stable.

### The HTML Never Changes

Once scheduled ingestion is running, the workflow becomes:

1. Every morning, open the dashboard HTML file.
2. It shows yesterday's transactions (data rebuilt at midnight or whenever you last ran the job).
3. You can drill into categories, see what was spent, and make decisions.
4. No manual import step, no re-running Python; the data is always fresh.

The dashboard is a static file, zero-server. The scheduled job only updates `dashboard/data.js`, which the HTML reads. This is intentional: you can open the dashboard offline, and when you reconnect, a cron job syncs new data in the background.
