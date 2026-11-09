# Cohort purity — the invisible confound

## The pattern

A source or partner landing entirely in one arm, or massively skewed, can inflate or deflate
the headline when that cohort converts differently than the rest.

| Example | Impact |
|---|---|
| Source A: 100% control, 2.6x conversion vs rest of control | **Understates** the campaign (removes the easiest cohort from comparison) |
| Source B: 100% test, 0.8x conversion vs rest of test | **Overstates** the campaign (adds the hardest cohort) |
| Source C: 85% test, 1.4x conversion | **Skews** test easy, control hard; mixing effects |

## How to catch it

```sql
SELECT {{source_field}}, {{cohort_field}}, count(*) n,
       round(100.0 * sum(outcome) / count(*), 2) pct
FROM {{contact_table}} GROUP BY 1, 2 ORDER BY 1, 2
```

If any source has >80% concentration in one arm, or zero in one arm, investigate its
conversion. Compute the headline with and without it, and flag the cause as suspected (e.g.
"source A is only in control, converts ~2.6x baseline conversion; including it understates
the campaign").

## Why it matters

A vendor contract or go/no-go decision often hinges on whether the campaign arm beat
control. An invisible skewed cohort can flip the answer. Document the removal even when it
does not change the final call — a reviewer will ask about it.

## Implementation

- Run the check on every campaign, upfront, before any comparisons.
- Compute the answer three ways: with all cohorts, with the skewed cohort removed, and with
  only the skewed cohort. Quote all three.
- State the removal rule plainly: "source A excluded from this view because [reason]; full
  cohort view is on a separate sheet."
