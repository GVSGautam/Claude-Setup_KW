-- Template queries behind a campaign deep dive.
-- Placeholders ({{like_this}}) stand in for your actual table/column names and date
-- literals. The JOIN / window / dedup LOGIC is the valuable part -- it is preserved exactly
-- from a real deep dive; only identifiers are templated.

-- ============ 0. AUDIT FIRST. Do not skip. ============

-- 0a. Snapshot freshness. Look for the last full rebuild, ignore maintenance/optimize rows.
DESCRIBE HISTORY {{contact_table}};

-- 0b. Observation ceiling per step. If these max() values differ, the steps are measured
--     over different windows and every downstream drop is exaggerated.
SELECT {{assignment_date}}, count(*) n,
       sum({{step1_flag}}) s1, max({{step1_ts}}) mx1,
       sum({{step2_flag}}) s2, max({{step2_ts}}) mx2,
       sum({{step3_flag}}) s3, max({{step3_ts}}) mx3,
       sum({{step4_flag}}) s4
FROM {{contact_table}} GROUP BY 1 ORDER BY 1;
-- Expect: ceilings differ by step when outcomes come from different sources. Ceiling for
-- the whole analysis = the earliest max(ts) across all steps you intend to compare.

-- 0c. Partial days. Launch day is usually incomplete.
SELECT {{assignment_date}}, round(100.0*sum({{attempted_flag}})/count(*),1) att_pct
FROM {{contact_table}} WHERE {{cohort_field}}='test' GROUP BY 1 ORDER BY 1;
-- Flag any day whose att_pct is far below the steady-state rate; exclude it from clean-
-- window comparisons.

-- 0d. Cohort purity. Any source sitting entirely in one arm contaminates the benchmark.
SELECT {{source_field}}, {{cohort_field}}, count(*) n
FROM {{contact_table}} GROUP BY 1,2 ORDER BY 1,2;

-- 0e. Quantify what excluding a skewed source does to the benchmark BEFORE excluding it.
SELECT CASE WHEN {{source_field}}={{skewed_source_value}} THEN 'skewed_source'
            ELSE 'rest of control' END grp,
       count(*) n, sum({{outcome_flag}}) outcome,
       round(100.0*sum({{outcome_flag}})/count(*),2) pct
FROM {{contact_table}} WHERE {{cohort_field}}='control' GROUP BY 1;

-- 0f. Flag vs timestamp. The *_submitted-style flags can be narrower than
--     "timestamp is not null".
SELECT {{cohort_field}}, {{pre_contact_conversion_flag}}, count(*) n,
       sum({{step1_flag}}) flag,
       sum(CASE WHEN {{step1_ts}} IS NOT NULL THEN 1 ELSE 0 END) ts
FROM {{contact_table}} GROUP BY 1,2 ORDER BY 1,2;

-- 0g. Validate a derived channel/platform column against a second system (e.g. an event
--     stream carrying device/OS properties). One value's rows should carry a corroborating
--     signal; the other value's rows should be largely absent from it.
WITH f AS (SELECT {{user_id}}, {{platform_field}} FROM {{contact_table}}),
     e AS (SELECT {{user_id}},
             max(CASE WHEN lower(coalesce({{os_property_json_path}},''))
                      IN ('android','ios') THEN 1 ELSE 0 END) mobile_os
           FROM {{event_table}}
           WHERE {{event_date}} BETWEEN {{window_start}} AND {{window_end}} GROUP BY 1)
SELECT f.{{platform_field}}, count(*) leads,
       sum(CASE WHEN e.{{user_id}} IS NOT NULL THEN 1 ELSE 0 END) seen_in_events,
       sum(coalesce(e.mobile_os,0)) mobile_os
FROM f LEFT JOIN e USING({{user_id}}) GROUP BY 1;


-- ============ 1. THE FUNNEL (sheet 1) -- raw flags, ties to the team's existing view ============
SELECT {{platform_field}}, count(*) leads, sum({{attempted_flag}}) att, sum({{connected_flag}}) conn,
       sum({{step1_flag}}) s1, sum({{policy_run_flag}}) prun, sum({{rejected_flag}}) rej,
       sum({{step2_flag}}) s2, sum({{serviceable_flag}}) svc, sum({{step3_flag}}) s3,
       sum({{step4_flag}}) s4, sum({{final_outcome_flag}}) fo
FROM {{contact_table}} WHERE {{cohort_field}}='test' GROUP BY 1;


-- ============ 2. CALLING / CONTACT ACTIVITY (sheet 2) ============
SELECT {{call_status_field}}, count(*) calls, count(distinct {{user_id}}) users,
       round(avg({{call_duration_field}}),1) avg_dur,
       round(percentile({{call_duration_field}},0.5),0) med_dur
FROM {{calls_table}} GROUP BY 1 ORDER BY 2 DESC;

SELECT {{call_outcome_field}}, count(*) calls FROM {{calls_table}} GROUP BY 1 ORDER BY 2 DESC;

SELECT {{attempt_no_field}}, count(*) calls, sum({{connected_flag}}) conn,
       round(100.0*sum({{connected_flag}})/count(*),1) conn_pct
FROM {{calls_table}} WHERE {{attempt_no_field}}<=6 GROUP BY 1 ORDER BY 1;

SELECT f.{{platform_field}}, c.{{status_group_field}}, count(*) calls,
       count(distinct c.{{user_id}}) users
FROM {{calls_table}} c JOIN {{contact_table}} f USING({{user_id}})
WHERE f.{{cohort_field}}='test' GROUP BY 1,2 ORDER BY 1,3 DESC;


-- ============ 3. TEST vs CONTROL (sheet 3) -- the clean specification ============
-- Equal observation window, skewed source out, pre-contact conversions out, partial launch
-- day out. Change the horizon and date range per the ceiling found in step 0b.
SELECT {{platform_field}}, {{cohort_field}}, count(*) n,
       sum(CASE WHEN {{step1_ts}} <= {{assignment_ts}} + INTERVAL {{horizon_days}} DAYS
                THEN 1 ELSE 0 END) step1_within_horizon
FROM {{contact_table}}
WHERE {{source_field}} <> {{skewed_source_value}}
  AND {{pre_contact_conversion_flag}} = 0
  AND {{assignment_date}} BETWEEN {{window_start}} AND {{window_end}}
GROUP BY 1,2 ORDER BY 1,2;

-- All steps on the window where all steps are observed equally (see step 0b for the
-- common ceiling).
WITH f AS (
  SELECT *, {{assignment_ts}} + INTERVAL {{horizon_days}} DAYS AS h_end
  FROM {{contact_table}}
  WHERE {{source_field}} <> {{skewed_source_value}}
    AND {{assignment_date}} BETWEEN {{window_start}} AND {{window_end}}
)
SELECT {{cohort_field}}, count(*) leads,
  sum(CASE WHEN {{step1_ts}} <= h_end THEN 1 ELSE 0 END) s1,
  sum(CASE WHEN {{step2_ts}} <= h_end THEN 1 ELSE 0 END) s2,
  sum(CASE WHEN {{step3_ts}} <= h_end THEN 1 ELSE 0 END) s3,
  sum(CASE WHEN CAST({{step4_ts}} AS timestamp) <= h_end THEN 1 ELSE 0 END) s4
FROM f GROUP BY 1 ORDER BY 1;

-- Feed several such specifications into scripts/sensitivity.py, loosest -> strictest.


-- ============ 4. CONFOUND CHECKS ============
-- Within-treatment cohorts. NOT performance -- see the never-do list in SKILL.md.
-- The tell: never-attempted test leads converting BELOW control.
SELECT {{call_cohort_field}}, count(*) n, sum({{step1_flag}}) s1,
       round(100.0*sum({{step1_flag}})/count(*),2) pct
FROM {{contact_table}} GROUP BY 1 ORDER BY 1;

-- Dial/contact latency. Caveat: a write-timestamp-derived "hours to first call" field
-- measures list-handover -> dial, not drop-off -> dial, unless validated otherwise.
SELECT {{platform_field}},
       CASE WHEN {{hours_to_first_contact}}<6 THEN 'a <6h'
            WHEN {{hours_to_first_contact}}<24 THEN 'b 6-24h' ELSE 'c 24h+' END bucket,
       count(*) n, sum({{step1_flag}}) s1, round(100.0*sum({{step1_flag}})/count(*),2) pct
FROM {{contact_table}} WHERE {{cohort_field}}='test' AND {{attempted_flag}}=1
GROUP BY 1,2 ORDER BY 1,2;

-- Partner / acquisition-source cohort. App/installed-only leg -- uninstalled users never
-- appear in an install/registration-keyed event stream.
WITH u AS (
  SELECT {{user_id}}, lower(coalesce({{utm_source_json_path}}, {{utm_source_fallback_path}})) utm
  FROM {{event_table}}
  WHERE {{event_date}} BETWEEN {{window_start}} AND {{window_end}}
    AND {{event_name_field}} = {{registration_event_name}}
  QUALIFY row_number() OVER (PARTITION BY {{user_id}} ORDER BY {{event_timestamp}} DESC) = 1
)
SELECT coalesce(u.utm,'(untagged)') partner, f.{{platform_field}}, count(*) n,
       sum(f.{{step1_flag}}) s1
FROM {{contact_table}} f LEFT JOIN u USING({{user_id}})
WHERE f.{{cohort_field}}='test' GROUP BY 1,2 HAVING count(*)>={{min_bucket_size}} ORDER BY 3 DESC;

-- Independent corroboration that a rejection/verdict event is automated, not persuadable:
-- how quickly does it fire relative to the triggering submission?
WITH f AS (SELECT {{user_id}}, {{step1_ts}} FROM {{contact_table}}
           WHERE {{step1_flag}}=1 AND {{step1_ts}} IS NOT NULL LIMIT 2000)
SELECT e.{{event_name_field}}, count(distinct e.{{user_id}}) u,
       avg(unix_timestamp(e.{{event_timestamp}})-unix_timestamp(f.{{step1_ts}})) avg_gap_s
FROM f JOIN {{event_table}} e ON e.{{user_id}}=f.{{user_id}}
   AND e.{{event_timestamp}} BETWEEN f.{{step1_ts}} - INTERVAL 60 SECONDS
                                 AND f.{{step1_ts}} + INTERVAL 60 SECONDS
GROUP BY 1 ORDER BY 2 DESC;
-- A rejection/verdict event firing within ~10s of the triggering submission for the great
-- majority of matched users is strong evidence it's an automated decision, not a
-- human-reviewed one.
