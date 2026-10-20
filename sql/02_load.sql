-- Data ingestion script for PostgreSQL
-- Run inside database 'compliance'

\copy compliance_events (id, fo_key, fo_name, role, pod_name, pod_group, mattermost_chat_id, event_ts, report_date, weekday, week_start, biweekly_period, status_submitted, is_missed_placeholder, initiative, status_symbol, initiative_status, initiative_category, violation_category, compliance_status, rule_violated, non_compliance_reason, non_compliance_description) FROM 'data/processed/compliance_events_clean.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');

-- Validate row count
DO $$
DECLARE
    row_count INTEGER;
BEGIN
    SELECT COUNT(*) INTO row_count FROM compliance_events;
    IF row_count <> 563 THEN
        RAISE EXCEPTION 'Ingestion count mismatch: expected 563, got %', row_count;
    ELSE
        RAISE NOTICE 'Ingestion successful: % rows loaded into compliance_events', row_count;
    END IF;
END $$;
