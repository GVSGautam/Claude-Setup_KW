# SMS Backup & Restore: Phone Setup (Samsung S22 Ultra)

Exporting bank SMS to an XML file readable on a Mac for writing parsers and running hands-off ingest.

## Why This App

- Produces machine-readable XML with verbatim message bodies (no header prepending, truncation, or reformatting that breaks per-issuer regex).
- ~130K Play Store reviews, over a decade old, standard recommendation.
- Free, no ads, no cloud requirement.
- Closed source (cannot audit), but does NOT send your messages to external servers — backups go directly to your chosen storage.

## Install

1. **Play Store** → search **"SMS Backup & Restore"**.
2. **Verify the publisher says `SyncTech Pty Ltd`** (not a copycat). Package name is `com.riteshsahu.SMSBackupRestore`.
3. Install and open.

## Permissions

4. It requests **SMS** and possibly **Contacts**. Grant SMS. **Deny Contacts** — you only need message bodies; names would just bloat the export.
5. It does **NOT** need to be your default SMS app (only required for restore, which you will never do).

## Configure the Backup

6. Tap **Set up a backup**.

7. **What to back up:**
   - Messages: **ON**
   - Call logs: **OFF**
   - MMS: **OFF** (bank alerts are plain SMS)

8. **Which messages (critical):**
   - Look for **"Select conversations"** or **"Back up only selected conversations"** — may be under *Advanced Options*.
   - Turn it **ON** and pick **ONLY bank sender IDs**:
     - `HDFCBK` (HDFC Bank)
     - `SBICRD` (SBI Credit Card)
     - `ATMSBI` (SBI ATM/Debit)
     - `ICICIB` (ICICI Bank)
     - `AxisBk` (Axis Bank)
     - `YESBNK` (Yes Bank)
     - `SCAPIA` or `FEDBNK` (Scapia/Federal Bank)
   
   **Why:** This keeps personal conversations, OTPs, app alerts, and family messages completely out of the export. Bank messages only = bank transactions only = exactly what the parser needs.

   If you don't see these exact senders in your Messages app, scroll through your SMS to find what your banks actually send as. Different cards may use different IDs (e.g., SBI Aurum may send from `SBIAUR`); pick all of them.

9. **Where to save:**
   - Choose **"Local storage / Phone storage"** (not Google Drive, Dropbox, or email).
   - This way the app never touches the network, and the backup stays on your phone until you move it.

10. **Skip scheduling for now.** We are doing a one-time dump so you can test the parsers. We will enable daily scheduled backup in Phase 4 once the importers are stable.

11. Tap **Back up now**.

It will write the file to `/storage/emulated/0/SMSBackupRestore/SMSBackupRestore_YYYYMMDD.xml` and show the path on screen when done. Note the date in the filename.

## Moving the File to the Mac

Android → macOS is tricky. Android File Transfer (Google's official tool) is abandoned and unreliable on Apple Silicon.

### Option A: USB + OpenMTP (Offline, Preferred)

1. Download and install **OpenMTP** (free, open source):
   ```bash
   # From https://openmtp.ganeshrvel.com/ or Homebrew:
   brew install openmtp
   ```

2. Connect the phone via USB.

3. On the phone, swipe down and tap **USB options** → set to **"File Transfer / MTP"** (not "Charge only").

4. Open OpenMTP on the Mac. The phone should appear.

5. Navigate to `/SMSBackupRestore/` and drag `SMSBackupRestore_YYYYMMDD.xml` to your Mac (or use the copy button in OpenMTP).

6. Move it to the repo:
   ```bash
   mkdir -p ~/Projects/personal-spends-tracker/data/sms
   mv ~/Downloads/SMSBackupRestore_*.xml ~/Projects/personal-spends-tracker/data/sms/
   ```

### Option B: Google Drive (If OpenMTP Doesn't Install)

1. On the phone, open SMS Backup & Restore and tap **Back up now** again (same config).

2. Instead of finishing, look for a **Share** button in the confirmation. Share the file to Google Drive.

3. On the Mac, open Google Drive in a browser, find the file, and download it.

4. Move it to the repo as above.

**Why this is slightly weaker than Option A:** The file passes through Google's servers (even though it's your own account and your own Drive), and you have to remember to delete it from Drive afterward. But the file only contains bank messages (no personal data) due to the filter in step 8.

## Verify It Arrived

```bash
cd ~/Projects/personal-spends-tracker/data/sms
ls -lh *.xml                  # file should be several hundred KB
grep -c "<sms " *.xml        # count bank messages
head -20 *.xml                # sanity-check format
```

If the file is <100 KB, the filter in step 8 may not have worked (too few bank messages selected). If the file is empty or unreadable, the SMS backup failed — try again from step 11.

## What's Inside

The XML structure is:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<smses count="NNN" backup_set="...">  
  <sms protocol="0" address="HDFCBK" date="TIMESTAMP" type="1" subject="null" body="HDFC Bank: Rs 425 debited from your account at Swiggy on 14-11-2026 22:47" toa="null" ...></sms>
  ...
</smses>
```

- `address` = sender ID (HDFCBK, SBICRD, etc.)
- `body` = the SMS text (verbatim)
- `date` = Unix timestamp in milliseconds
- `type="1"` = received message (vs. type="2" = sent)

No reformatting, no truncation, no headers — exactly what the per-issuer parser regex needs.

## Troubleshooting

**OpenMTP won't see the phone:**
- Close OpenMTP.
- On the phone, swipe down and tap **USB options** → toggle to **Charge only**, then back to **File Transfer / MTP**.
- Unplug and replug the USB cable.
- Reopen OpenMTP.

**The phone shows "File Transfer / MTP" but OpenMTP still does not see it:**
- Check System Preferences → General → Software Update on the Mac (if MTP support is outdated).
- Try restarting the Mac if you just installed OpenMTP.
- Fall back to Option B (Google Drive).

**The backup file is tiny (<100 KB):**
- The filter in step 8 may not have worked. Check that you selected "Select conversations" and actually tapped bank sender IDs.
- If you selected the senders but the count is still low, you may not have many bank messages on the phone (phone was reset, messages deleted, or banks use different sender IDs than expected).
- Temporarily disable the conversation filter (go back to Set up a backup, turn off "Select conversations") and back up ALL messages to see what senders actually exist. Then re-enable the filter with the correct senders.

## Next: Writing the Parser

Once the XML is in `data/sms/`, the next step is `src/import_sms.py`. It will:

1. Parse the XML and extract `address`, `body`, `date` for each SMS.
2. Run per-issuer regex patterns (one for each `address` like HDFCBK, SBICRD, etc.) to extract amount, merchant, and debit/credit from the body.
3. Tag each transaction `provisional: true` and `source: "sms"` so it is superseded when the statement arrives (no double-counting).
4. Store them alongside statement transactions.

The regex patterns come from the real message bodies in your XML — no guessing. This is why a sample is critical before writing the importer.
