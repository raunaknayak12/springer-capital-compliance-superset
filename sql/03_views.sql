-- Analytical views for Apache Superset
-- Database: compliance

-- 1. FO-Day Grain Compliance View (Core unit of compliance analysis)
CREATE OR REPLACE VIEW v_fo_day_compliance AS
SELECT
    fo_key,
    fo_name,
    pod_group,
    report_date,
    weekday,
    week_start,
    biweekly_period,
    COUNT(*) FILTER (WHERE NOT is_missed_placeholder) AS initiatives_reported,
    COUNT(*) FILTER (WHERE initiative_status = 'Done') AS done,
    COUNT(*) FILTER (WHERE initiative_status = 'In Progress') AS in_progress,
    COUNT(*) FILTER (WHERE initiative_status = 'Not Done' AND NOT is_missed_placeholder) AS not_done,
    BOOL_OR(is_missed_placeholder) AS eod_missed,
    CASE 
        WHEN BOOL_OR(is_missed_placeholder) THEN 'Bad'                                              -- R1: Missed EOD
        WHEN COUNT(*) FILTER (WHERE NOT is_missed_placeholder) < 2 THEN 'Bad'                       -- R2: < 2 initiatives
        WHEN BOOL_OR(NOT is_missed_placeholder AND status_symbol IS NULL) THEN 'Bad'                -- R3: Missing symbol
        ELSE 'Good'
    END AS violation_category,
    CASE 
        WHEN BOOL_OR(is_missed_placeholder) THEN 'Non-compliant'
        WHEN COUNT(*) FILTER (WHERE NOT is_missed_placeholder) < 2 THEN 'Non-compliant'
        WHEN BOOL_OR(NOT is_missed_placeholder AND status_symbol IS NULL) THEN 'Non-compliant'
        ELSE 'Compliant'
    END AS compliance_status,
    CASE 
        WHEN BOOL_OR(is_missed_placeholder) THEN 'R1: Missed EOD update'
        WHEN COUNT(*) FILTER (WHERE NOT is_missed_placeholder) < 2 THEN 'R2: < 2 initiatives reported'
        WHEN BOOL_OR(NOT is_missed_placeholder AND status_symbol IS NULL) THEN 'R3: Missing status symbol'
        ELSE 'None'
    END AS rule_violated,
    -- Informational check for R4: Standard CRM/Cadence task
    BOOL_OR(LOWER(initiative) LIKE '%crm%' OR LOWER(initiative) LIKE '%cadence%') AS has_crm_initiative
FROM compliance_events
GROUP BY fo_key, fo_name, pod_group, report_date, weekday, week_start, biweekly_period;


-- 2. FO Miss Streak View (Operational Watchlist: >= 2 consecutive missed days)
CREATE OR REPLACE VIEW v_fo_miss_streak AS
WITH daily_status AS (
    SELECT
        fo_key,
        fo_name,
        pod_group,
        report_date,
        compliance_status,
        eod_missed,
        ROW_NUMBER() OVER (PARTITION BY fo_key ORDER BY report_date) AS rn,
        ROW_NUMBER() OVER (PARTITION BY fo_key, eod_missed ORDER BY report_date) AS rn_status
    FROM v_fo_day_compliance
),
streaks AS (
    SELECT
        fo_key,
        fo_name,
        pod_group,
        report_date,
        eod_missed,
        (rn - rn_status) AS streak_group
    FROM daily_status
)
SELECT
    fo_key,
    fo_name,
    pod_group,
    MIN(report_date) AS streak_start_date,
    MAX(report_date) AS streak_end_date,
    COUNT(*) AS consecutive_missed_days
FROM streaks
WHERE eod_missed = TRUE
GROUP BY fo_key, fo_name, pod_group, streak_group
HAVING COUNT(*) >= 2;


-- 3. FO Scorecard Summary View
CREATE OR REPLACE VIEW v_fo_scorecard AS
SELECT
    fo_name,
    pod_group,
    COUNT(*) AS total_logged_days,
    COUNT(*) FILTER (WHERE compliance_status = 'Compliant') AS compliant_days,
    COUNT(*) FILTER (WHERE compliance_status = 'Non-compliant') AS non_compliant_days,
    ROUND((COUNT(*) FILTER (WHERE compliance_status = 'Compliant')::NUMERIC / COUNT(*)) * 100, 1) AS compliance_rate_pct,
    MAX(report_date) FILTER (WHERE compliance_status = 'Non-compliant') AS last_missed_date,
    SUM(initiatives_reported) AS total_initiatives,
    SUM(done) AS total_done,
    ROUND((SUM(done)::NUMERIC / NULLIF(SUM(initiatives_reported), 0)) * 100, 1) AS completion_rate_pct
FROM v_fo_day_compliance
GROUP BY fo_name, pod_group;
