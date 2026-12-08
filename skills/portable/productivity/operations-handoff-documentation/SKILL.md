---
name: operations-handoff-documentation
description: "Use when handing off live ops. Document decisions and traps."
version: 1.0.0
author: {{YOUR_NAME}}
license: MIT
metadata:
  hermes:
    tags: [operations, handoff, telecalling, vendor-management, decision-record]
    category: productivity
    related_skills: [data-analysis-reporting]
---

# Operations handoff documentation

When you are handed off a live operations role (vendor management, call campaigns, recurring analysis, weekly reports), the successor inherits not just the current state but the traps you learned, the decisions already made, and the dependencies nobody wrote down. A good handoff doc lets them move fast and avoid your mistakes.

## When to Use

- Handing off a live operational responsibility (vendors, recurring campaigns, monthly snapshots, standing reports).
- Consolidating institutional knowledge that sits only in one person's workbooks and email.
- Documenting why a past decision was made, so the next person does not reopen it.
- Flagging open loops and commercial arrangements before the handover meeting.

## Structure: 11 sections in this order

The order is chosen to make the doc skimmable. Someone picking it up at section 4 should
still land on the right question. Someone who reads all 11 knows the full scope.

**0. Read this first** — the five things that matter most in the first two weeks, and the five traps that have already burned this workstream. This is your first scan, 60 seconds.

**1. Operating model** — who calls whom (vendors, channels, control arm), campaigns (with CRM stage names exactly as the system calls them), programmes (the products / offers), and when each vendor changed.

**2. Vendors** — who is on contract, the rates, the SLAs, the latest agreement status, known issues with each one, and who the contacts are. Include the last 2–3 months of invoices if something is disputed, and commercial terms that are not yet live.

**3. Rhythm of the job** — the daily/weekly/monthly heartbeat. What dashboards to check, when snapshots run, who gets reports, whether targets are monthly or quarterly. Include the **target-setting ladder** (the agreed logic for why a number is what it is) so the next person does not re-litigate it.

**4. Where performance stands** — the latest numbers from the last snapshot. No context yet, just the table and the pattern. The read should take 60 seconds: "AI is ahead on Form Drop, behind on MPIN, human is at or below control." Callouts in a bulleted list below the table, not in the narrative.

**5. The live campaign questions** — a subsection per campaign that is running or recently launched. For each:
  - **Latest read is [date/source].** Outdated numbers surface fast if you say where the benchmark came from.
  - What the data says, in one sentence.
  - Open question or contention.
  - Cost if relevant, or the size of the spend at risk.
  - Where the analysis stops (data cutoff, what is unmeasurable).

**6. Data and tooling map** — tables (what they are, traps in them), dashboards and what to trust, any skills or playbooks that exist, and where working files are stored. Do NOT repeat codebase maps or tool schemas; list the specific data-warehouse tables, analytics properties, and dashboard identifiers that were actually used.

**7. Open loops, by owner** — what needs to close before the role is fully owned. Table: Owner · Item · Why it matters. The "Why" is one line saying what unblocks or what is at risk. Do not leave this vague. "Get the vendor to confirm" is not actionable; "Is a 1-second call billed as 30 seconds? Worth Rs X in [month] alone" is concrete.

**8. Decisions already made — do not reopen without new evidence** — the agreements your predecessor fought for. Bullet each one. This prevents re-litigating the same choice. Examples: "Target logic: match control, then DSA, then vendor proposes. Monthly. Lift vs control, not MoM growth." or "One vendor's campaigns stay OUT of the monthly snapshot."

**9. Corrections log** — several figures published in past reports were later shown wrong. If the new owner meets one circulating, here is the current value and why. This saves rework and re-publication.

**10. People, access and decision rights** — contacts, accounts, spending approval chain, meeting cadence. This is what cannot be found in email or Slack threads. Yellow-highlight cells that need filling before the handover meeting — do not leave it for "we'll figure it out."

**11. Suggested first week** — a 5-day plan. Day 1 reads and preliminary checks, day 2–4 concrete actions, day 5 raise blockers. It is a pacing guide, not a task list.

## Pacing and audience

The doc is written for the successor, not the exiting owner. Assume they have domain knowledge (they know what a calling campaign is) but not context (they do not know your vendors, contracts, or what broke last week).

Length target: **8–12 pages**. Single-spaced, 10pt Calibri. If it exceeds 12 pages, you have scope creep. Move operational procedures to a separate skill, working examples to a separate playbook.

**Yellow highlights** mark placeholders and decisions the exiting owner must fill in or confirm before the handover meeting: contact names, go-live dates, spending authority, internal metrics not on file. Do not leave the doc unfinished.

## Content traps

### 1. Do not embed raw workbook screenshots or attach invoice PDFs.

Reference them: "The latest monthly snapshot lives at `~/Desktop/Telecalling/Oct 29/Calling_Snapshot_Oct29.xlsx`; sheets 2–3 hold connectivity and conversion." If a number is disputed, say which invoice it comes from and where the discrepancy sits. Do not paste the invoice.

### 2. Do not list every person who ever worked on this.

List the **current** owner, the **backup**, and the person who can grant access. If a colleague owns the funnel notebook, name them and note that they are a single-person dependency. The handoff is about continuity, not history.

### 3. Do not write commercial terms as proposals or negotiations.

Write what is **actually signed or in force**. If a contract is in negotiation, say so in open loops and show which clauses are contested. Dated contract terms belong in a references section or separate contracts folder, not the body.

### 4. Never leave a yellow-highlight cell unfilled.

If the exiting owner does not know something (e.g. "[[Vendor wind-down status: not on file]]"), that blank IS the deliverable — it tells the successor what to ask first. Make it explicit. Do not hide uncertainty. Yellow-highlighted blanks signal the handover meeting what needs resolving before day 1.

### 5. Do not explain the history of past failures unless it teaches the current rule.

Good: "October 2026 build was invalidated by applying a short equal window (D3) to already-truncated data, producing a false null. Fix both the data staleness and the method, or neither." (This is a rule.)

Bad: "In Sept we were using a specific internal funnel table and in early Oct we realized it was frozen..." (This is narration.)

If the story is longer than 1-sentence rule + 1-sentence mechanism, it goes in a decision-record or session note, not the handoff.

## Format and delivery

**Single Word .docx file** (not a folder of Markdowns, not a web page). Use heading hierarchy (Heading 1 for sections 0–11, Heading 2 for subsections). Bold and highlight strategically:
- **Bold** for key terms and decision boundaries (vendor names, stage names, campaign names, decision-critical numbers).
- **Yellow highlight** for `[[fill-in placeholders]]` and decisions the exiting owner must confirm.
- **Red** for numbers that are wrong or outdated (use sparingly; the "Corrections log" is for this).

Tables where data is dense: use readable font (Calibri 10pt), constrain row height so dense cells do not sprawl, header-row shading (dark background, white text) for one-scan readability. Alternate row backgrounds (white/light grey) to ease eye tracking across wide tables.

Keep the doc to 1-inch margins and avoid centering — left-flush text with intentional gaps between sections reads faster. Do not add decorative elements; clarity and density of signal beat style.

## Implementation example

A Telecalling Operations handoff (Dec 2026) was the template that generated this skill. It covered a live vendor stack (three calling vendors, one never-called control), recurring monthly analysis (snapshots, targeting, vendor reviews), and commercial negotiation (one vendor's contract in negotiation, another vendor's wind-down not yet scoped). Read `${VAULT_ROOT}/02 Projects/{{PROJECT}}/{{PROJECT}} Operations - Handoff.docx` for the exact structure and tone.

## Pitfalls from first use

- **Data dates matter.** Write every number with its source and date: "Latest read is the 29 Oct snapshot" not "Calling is performing well." If a snapshot is stale, say how stale and what it means (e.g. "29 Oct snapshot; nothing after 23 Oct measured yet, so November lift is unmeasurable").
- **"Status not on file" is a plan.** When the exiting owner does not know if something is live (a new vendor's go-live date, another vendor's wind-down plan), do NOT guess. Yellow-highlight it and move on. The handover meeting will resolve it.
- **Open loops table must be actionable.** "Get answer from X" is not actionable; "Confirm: is a 1-second call billed as 30 seconds? Affected October's Rs 12.7L bill" is concrete. Every row should tell the successor what question to ask and why the answer matters.
- **Sections 7 and 10 are where successors will spend the most time.** Do not shortchange them. If the exiting owner lacks some contact names or access rights, fill what exists, yellow-highlight what does not, schedule a 30-min call to close those cells. Do not leave the handoff incomplete.

## Journal and version control

Store the final doc in the project folder (e.g. `${VAULT_ROOT}/02 Projects/{{PROJECT}}/{{PROJECT}} Operations - Handoff.docx`), **not** in Personal or a session folder. This is a living document: when access is granted or a contact changes, the successor updates it in place (do not version it; overwrite). 

Create a session note in the Data Vault when you hand it off (e.g. `${VAULT_ROOT}/02 Projects/{{PROJECT}}/Sessions/<YYYY-MM-DD> {{PROJECT}} Operations Handoff.md`), linking to the doc. This keeps a record of when the handoff happened and what state it captured.
