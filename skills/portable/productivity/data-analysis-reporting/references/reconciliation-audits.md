# Reconciliation Audits — Comparing Against Prior Reports

## When Prior Reports Disagree

When two published reports give different base numbers (e.g., Funnel View: 55,694 leads / 1,944 PAN vs. Reason Conversion: 55,549 leads / 1,799 PAN), query the row-level difference before building on either.

### The 145-row pattern (PAN case)

Gap of exactly 145 in both leads and PAN count suggests a single cohort exclusion, not data drift. Hypothesis: `pan_before_call` flag.

**Audit query**:
```sql
SELECT 
  pan_before_call,
  COUNT(*) leads,
  SUM(CASE WHEN pan_submitted=1 THEN 1 ELSE 0 END) pan_count
FROM temp.funnel_table
GROUP BY 1
```

If the delta matches exactly, a cohort rule was applied. Check which report mentioned it — if neither did, both are incomplete.

### Naming the exclusion rule

Each report must state:
- **Include**: "All leads, 15–23 Oct, test cohort."
- **Exclude**: "Leads with pan_before_call=1 (145 rows, customers who submitted PAN before the first dial)."
- **Base after exclusion**: 55,549 leads, 1,799 PAN.

Without this, the reader cannot evaluate whether the report is fair, comparable, or reproducible.

### Timestamp mismatches

When different steps have different max timestamps (pin_entry ends 21 Oct, pan continues to 23 Oct), the problem is not disagreement — it is a truncation artefact.

**What this means**:
- Any metric on pincode that mixes leads from after 21 Oct is measured on an incomplete window.
- Test vs. control comparisons on pincode are unequal: control may have more time to complete pincode than test (or vice versa).
- A step-level drop ("PAN to pincode converts at 35%") cannot be trusted without confirming both arms have equal time.

**Fix**: Equalise the window explicitly. If unavoidable (one source refreshes hourly, another daily), document it as a limitation.

## Reconciling Call vs. Funnel Counts

A funnel table often differs from the call table on downstream metrics. Example:
- Funnel: 18,105 users connected (based on funnel flags).
- Call table: 24,851 users with a completed call (call_status = 'completed').

These measure different things:
- Funnel: a flag fired at a step (user submitted PAN) within their lead's observation window.
- Call: a vendor-reported call outcome.

They are both correct but cannot be mixed. State the rule for each:
- **Funnel connected**: lead_connected_flag = 1 (binary, scoped to lead's own window).
- **Call completed**: call_status = 'completed' (vendor outcome, may span multiple calls).

Pick one. If both are needed, use them in different sections and never call one "the" number.

## Partial-Day Handling

When a date has anomalously low dialing (e.g., 40% of leads on 15 Oct were attempted vs. 99.7% on 16–23 Oct):
- Treat it as a partial launch day.
- Exclude it from any arm-level comparison.
- If it is included, flag it explicitly: "15 Oct had only 40% coverage and is included in control only; results may be sensitive."

Do not hide partial days in a date range. State the coverage % by date for the reader's judgment.

## Sign-Off Checklist

Before finalizing a report that references a prior report:

- [ ] All base discrepancies are explained (row-level query shown, rule named).
- [ ] Observation windows are equal across all steps, or unequal windows are flagged per step.
- [ ] Timestamp ceilings per step are documented (when pincode data ends, when pan data ends, etc.).
- [ ] Any excluded cohorts are named and counted ("DSA removed: 692 control rows, 0 test rows").
- [ ] If re-using flags (pan_submitted, connected, etc.), the definition is restated, not assumed.
