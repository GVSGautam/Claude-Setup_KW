---
name: data-analysis-reporting
description: "Use when building reports. Audit data and test."
version: 1.0.0
author: Nous Research
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [analysis, statistics, excel, sql, reporting, hypothesis-testing]
    category: productivity
    related_skills: [xlsx, grounded-citations]
---

# Data Analysis Reporting Skill

Build data-driven business analysis reports from SQL queries: audit data integrity, test statistical hypotheses, structure findings in multi-sheet workbooks with method and caveats. Not for:
- Ad hoc exploratory analysis (spike skill).
- Dashboards or BI tools (dashboard work).
- Narrative-first writing (humanizer skill).

## When to Use

You are building a **report** (not just exploring) that:
- Answers specific questions with quantified findings.
- Draws from SQL-queryable data and requires auditing (window checks, cohort splits, counts).
- Needs statistical validation (significance tests on proportions, conversions, lifts).
- Will be circulated and must document assumptions, limitations, method.
- Uses openpyxl to produce a styled multi-sheet workbook.

## Prerequisites

- SQL access to the data warehouse. Confirm the DB connection and test one query before building the analysis.
- Python 3.8+ with `openpyxl` (`pip install openpyxl`).
- Optional: `scipy.stats` for advanced hypothesis testing (though two-proportion z-tests are implementable via stdlib).
- A clear set of questions or hypotheses, ideally written down before querying.

## Procedure

### 1. Data Audit (BEFORE analysis)

Build a CTE (or temp table) defining the analysis universe. Query it to answer:

**Window checks**: Do all steps have equal observation windows?
- For each metric (PAN submission, pincode entry, etc.), find `min(timestamp)` and `max(timestamp)` per lead cohort.
- If steps have different cutoffs (e.g., pincode ends at 21 Oct but form-fetch runs to 23 Oct), leads are measured unequally. State the chosen window explicitly and explain why it is fair.
  - **Pitfall**: Unequal observation windows mechanically exaggerate downstream drops. If a later step is measured over a shorter window, it will look worse even if behaviour is identical. Equalise the window or flag the limitation in method.
  - **Reconciliation step**: When comparing against a prior report, query the exact row-level differences before asserting which is right. A 145-row delta might be a cohort exclusion (pan_before_call), a refresh boundary, or a methodological choice — but it must be named. Recompute both to confirm the rule. A report that hides scope is silent on credibility.

**Cohort purity**: Are test and control truly separate, or does a high-performing channel contaminate the benchmark?
- Check channel/source distributions per arm: `SELECT source, cohort, count(*) FROM base GROUP BY 1, 2 ORDER BY 1, 2`.
- If one source sits entirely in control (or entirely in test), decide whether it belongs: does it inflate the control or bias against calling? Document the choice.
  - **Pitfall**: A best-in-class channel only in control (e.g., DSA) inflates the benchmark and biases the comparison against the treatment. Exclude it and note why.

**Base sanity**: Do the numbers make sense?
- Total leads, by cohort.
- Progression counts per step (should be monotonically decreasing).
- Date coverage and any obvious gaps (e.g., no events after a hard cutoff).

Build a single SQL query or temp table that you can re-run to produce the dataset once. All downstream analysis flows from this one clean source.

### 2. Define Hypotheses and Metrics

State each question as a hypothesis:
- **Null**: Calling has no effect on PAN submission rate.
- **Alternate**: Calling increases PAN submission rate.

For each hypothesis, specify:
- **Primary metric**: e.g., "PAN submitted within 3 days of lead date".
- **Comparison**: test arm vs control arm, or within-test splits (platform, call-outcome cohorts).
- **Subgroups**: Any breakdowns you expect to be material (e.g., app vs web, bank, channel).

### 3. Run Pairwise Comparisons with Statistical Testing

For each metric and comparison:

**Two-proportion z-test** (standard for binary outcomes like "submitted yes/no"):

```python
def z_test_two_prop(x1, n1, x2, n2):
    """Two-proportion z-test, two-tailed.
    x1, n1: successes and total in arm 1.
    x2, n2: successes and total in arm 2.
    Returns: z-statistic, p-value.
    """
    import math
    if n1 == 0 or n2 == 0:
        return None, None
    p1, p2 = x1 / n1, x2 / n2
    p_pooled = (x1 + x2) / (n1 + n2)
    se = math.sqrt(p_pooled * (1 - p_pooled) * (1/n1 + 1/n2))
    if se == 0:
        return None, None
    z = (p1 - p2) / se
    # Two-tailed p-value
    p_val = 2 * (1 - 0.5 * (1 + math.erf(abs(z) / math.sqrt(2))))
    return z, p_val
```

For every comparison, report: test %, control %, diff (pp), lift (ratio), z-statistic, p-value.

Interpret conservatively: p < 0.05 is "not significant" when the base is small or the effect is close to zero. Do not overstate confidence.

**Pitfall**: Do not compare within-treatment cohorts (e.g., "long call vs short call" within test) and treat them as causal. High talk-time correlates with engagement, which drives conversion — but the agent did not cause the engagement. Only test-vs-control differences are clean.

### 4. Build Support Tables

For each major finding, create a support table that answers a specific sub-question. Do not throw all numbers at the reader.

Examples:
- "Where is the drop?" → Step-to-step conversion rates by platform.
- "Which reasons convert high?" → Reason tags with conversion %, lift vs control, per bank.
- "Is the effect real?" → Comparison with and without suspected confounders (e.g., DSA on/off).

Label any table cells under a minimum base (typically 10 rows) as "n<10" or grey them out. Small bases produce noisy estimates.

### 5. Document Assumptions and Limitations

In the workbook (method sheet or appendix), explicitly state:
- **Window**: Which observation period was chosen and why.
- **Cohort exclusions**: Any arms or channels removed and justification.
- **Data source**: Table, snapshot date, refresh frequency.
- **Hypothesis tests**: e.g., "Two-proportion z-test, two-tailed, p < 0.05 for significance."
- **Known limitations**: e.g., "Web users never installed the app, so web-side metrics are incomplete." "Timestamp precision is daily, so latency is vendor-lag, not true customer latency."

**Pitfall**: Limitations are not optional sections to hide in a footnote. They are findings. If a measurement cannot answer a question, say so. Do not leave the reader inferring scope from silence.

### 6. Structure the Workbook

Use a findings-first, method-last order:

1. **Start here** (sheet 0): One-line answer to each main question. What changed from prior work and why. Base (N, window, exclusions).
2. **Q1, Q2, Q3...** (sheets 1–N): One finding per sheet, with the primary table and supporting sub-tables. Reads that explain the numbers.
3. **Extra** (optional): Secondary analysis that is correct but not essential (trade-offs, confounds, what cannot be measured).
4. **Method & Caveats** (sheet final): Full procedure, window choices, cohort decisions, statistical method, known limitations.

Style:
- White bold header row on navy background.
- Highlight cells that are "red" (worse than control or negative) in light red; "green" (better) in light green; "grey" (definitional, measured by construction) in light grey.
- Embed one-line reads under each table explaining what it shows. Do not paste numbers into prose; let the table speak and the read adds context.
- Use `references/` files in the workbook for anything that is topically correct but not in-line (e.g., decision tables, reproducible queries, domain notes on why a metric matters).

### 7. Verify Before Handoff

- **Base check**: Dumps of the test/control base by platform, channel, date — do the N's match SQL and make sense?
- **Metric spot check**: Pick one test-vs-control comparison. Manually re-query and confirm percentages and z-score.
- **Significance**: If p > 0.05, make sure the sheet says "not significant," not "showed a trend." Do not upgrade null results to borderline findings.
- **Reads match tables**: Every green/red highlight has a corresponding sentence.
- **Limitations are named**: The reader should know what questions the data cannot answer before they finish reading.

## Pitfalls Summary

| Issue | Rule |
|---|---|
| Unequal observation windows | Equalise all steps to the same window, or document the step-level ceiling explicitly and flag that later steps appear worse. |
| Contaminated control | Exclude high-performing channels that sit entirely in one arm; note the exclusion and row count delta. |
| Within-treatment splits | Do not compare long-call vs short-call within test and claim causation. Only test-vs-control is clean. |
| Small-base noise | Grey out or mark cells with n < 10; do not build narrative on them. |
| Unequal time coverage | If test started earlier than control, or control ended later, test sample is systematically different. Check date distributions. |
| Forgetting limitations | A measurement that cannot answer a question is a finding. Name it. |
| Overstating significance | p = 0.10 is "not significant"; do not call it a trend or weakly significant. |

## Example Query Pattern

```sql
WITH base AS (
  SELECT
    lead_id, user_id, lead_date, cohort, platform, source,
    CASE WHEN pan_submit_timestamp IS NOT NULL THEN 1 ELSE 0 END AS pan_submitted,
    CASE WHEN pin_entry_timestamp IS NOT NULL THEN 1 ELSE 0 END AS pin_entered,
    CASE WHEN emp_entry_timestamp IS NOT NULL THEN 1 ELSE 0 END AS emp_entered,
    CASE WHEN form_fetch_timestamp IS NOT NULL THEN 1 ELSE 0 END AS form_fetched
  FROM raw_funnel
  WHERE lead_date BETWEEN '2026-10-15' AND '2026-10-18'
    AND source != 'dsa'  -- exclude contaminated cohort
    AND DATEDIFF(pan_submit_timestamp, lead_date) <= 3  -- equal window per step
),
metrics AS (
  SELECT
    cohort, platform,
    COUNT(*) leads,
    SUM(pan_submitted) pan_count,
    ROUND(100.0 * SUM(pan_submitted) / COUNT(*), 3) pan_pct,
    -- etc.
  FROM base
  GROUP BY cohort, platform
)
SELECT * FROM metrics ORDER BY platform, cohort;
```

## Reference Files

- `references/two-proportion-z-test.md` — Formula and worked example.
- `references/significance-interpretation.md` — When to say "significant", "not significant", "trend", "inconclusive."

## References

- `references/workbook-layout.md` — layout conventions for the delivered workbook, and the
  openpyxl chart-destruction trap that silently ruins hand-styled charts.
