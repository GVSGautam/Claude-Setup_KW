# Detecting batch vs real-time in claimed real-time campaigns

## The signal

When a campaign is claimed to be real-time (e.g., a drop-off/submission event triggers an
immediate contact action), the timestamp distribution should be roughly uniform across the
day. Real-time systems spread events across a large number of distinct clock-minutes per
day when measured over thousands of rows (illustratively, on the order of ~90 distinct
HH:MM values per day).

Batch systems land in a handful of distinct HH:MM values per day — the times scheduled jobs
run.

Do NOT trust claimed ship dates. Check the telemetry.

## How to measure

```python
df['hhmm'] = df['timestamp'].dt.strftime('%H:%M')
spread = df.groupby('lead_date')['hhmm'].nunique()
print(f"Distinct HH:MM per day: {spread.mean():.0f} ± {spread.std():.1f}")
```

Batch: a handful (e.g. 2–4) distinct values per day, very low std (usually all the same
times every day).
Real-time: tens to 100+ distinct values per day, high std (varies by lead volume).

## Calibration pattern (illustrative, not real figures)

| Arm | Timestamp field used | Distinct HH:MM / day | Hours span | Character |
|---|---|---|---|---|
| Known genuine real-time positive control | record creation timestamp | ~90 | 24 | Real-time |
| Claimed real-time arm A | record creation timestamp | ~1.5 | 3 | Batch |
| Claimed real-time arm B | record creation timestamp | ~1.5 | 3 | Batch |
| Claimed real-time arm C | record creation timestamp | ~1.0 | 3 | Batch |

### What the numbers mean

A batch arm's leads over a two-week window might land at only a dozen or so distinct
clock-minutes across the entire window. On a single day, dozens of leads might all arrive
within a fraction of a second of each other, in a continuous loop. Customers do not all
abandon forms in the same few seconds; a machine wrote them.

By contrast, a genuinely real-time arm's leads scatter to over a thousand distinct
clock-minutes and all 24 hours, with gaps of a few minutes between consecutive leads even
on a single day.

**The finding pattern**: a claimed real-time intervention's batch signature not changing
after its stated launch date means either (a) it shipped but the backend still
batch-processes timestamps, or (b) it did not ship. Use this to **rule out real-time as a
candidate explanation** before you measure for a real-time effect. You cannot find what is
not there.

## Warnings

- **Write-time vs event-time confusion**: If a timestamp is a **write time** (when the row
  was inserted into the table), not an **event time** (when the action occurred), it will
  show batch even if the action was real-time. A "record creation timestamp" field is
  typically a batch insert timestamp. A genuinely real-time dial could still produce a
  batched datastore insert if the backend collects leads and writes them in a loop. Always
  pair this test with a second independent source: call timestamps from the dial table,
  agent-stamped event logs, or call-completion patterns. If both sources show batch, the
  feature either shipped batch or not at all.
- **Positive control from a different dataset**: When benchmarking against a known
  real-time campaign, verify they sit in the same table and column as the test arms. If the
  positive control lives in a different dataset (e.g. a human-agent-channel dataset) than
  the test arms (e.g. an automated-channel dataset), they may be separate systems with
  potentially different write cadences. A batch signature in one dataset does not imply the
  other is also batch — use it as a prior on what real-time looks like, not as a
  like-for-like comparison. Flag this separation in the workbook.
- Time zones matter. If timestamps are in UTC and the batch jobs run on a local-time
  schedule, the spread will look like batch even if events are scattered. Always convert to
  the campaign's local time.
- Partial days (launch day, outages) will have lower spread. Measure over 3+ full days in
  normal operation.
