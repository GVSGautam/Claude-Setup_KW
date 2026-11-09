# Statistical Significance Interpretation

## Decision Tree

1. **Is p < 0.05?**
   - **YES** → "Statistically significant" OR "significantly different" (always directional: "higher", "lower", "better", "worse").
   - **NO** → Go to step 2.

2. **Is p < 0.10 AND base is large (n > 500 per arm)?**
   - **YES** → "Suggestive evidence," "marginal significance," or "approaching significance" (cautious language; still mostly a null result).
   - **NO** → Go to step 3.

3. **All other cases**:
   - "Not statistically significant," "no detectable difference," or "no evidence of effect."
   - **NEVER** say "trend," "marginally significant," "weakly significant," or "heading in the right direction" unless p < 0.10 AND base is large.

## Common Mistakes

| Mistake | Correct |
|---|---|
| "PAN is trending up" (p=0.35) | "No difference in PAN rates." |
| "Long calls show a 2x lift" [within-test comparison] | "Engaged customers stay on phone longer; comparison is confounded and not causal." |
| "Control is 7.95%, test is 8.71%, so calling works" [p=0.59] | "No detectable difference (p=0.59)." |
| "The effect is weak" [inferring from p < 0.05] | "The effect is real and statistically significant at p < 0.05." (Magnitude is separate from significance.) |
| "Inconclusive" [when p > 0.05] | Use p > 0.05 only when the true effect is meaningfully close to zero and the base is large enough to detect it; say "not significant." |

## Caveat: Small Bases

When one arm has n < 30:
- A true 10pp effect might be missed 40% of the time (low power).
- Report: "No detectable difference; power is limited due to small control base."
- Do NOT upgrade to "no effect proven" — that conflates power with proof.

## Caveat: Within-Treatment Confounds

When comparing cohorts WITHIN the test arm (e.g., "Connected >60s vs Connected <30s"):
- Correlation ≠ causation.
- "Long calls convert at 16% vs control's 8%, so length causes conversion." is **wrong**.
- Correct: "Connected customers stay on the phone longer AND convert higher — both are driven by engagement, not by talk-time itself."
- Evidence: "Leads never attempted in test convert at 4.33%, worse than control's 7.95% — calling them did not harm them, so the list is sorted by quality."

Only test-vs-control is causal in a quasi-experimental design without randomization.
