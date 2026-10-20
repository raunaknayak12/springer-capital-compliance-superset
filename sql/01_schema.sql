-- Schema definition for Pod Initiative Compliance Analytics
-- Database: compliance

DROP TABLE IF EXISTS compliance_events CASCADE;

CREATE TABLE compliance_events (
    id                          INTEGER PRIMARY KEY,
    fo_key                      VARCHAR(100) NOT NULL,
    fo_name                     VARCHAR(100) NOT NULL,
    role                        VARCHAR(50) NOT NULL,
    pod_name                    VARCHAR(150) NOT NULL,
    pod_group                   VARCHAR(150) NOT NULL,
    mattermost_chat_id          VARCHAR(100),
    event_ts                    TIMESTAMP NOT NULL,
    report_date                 DATE NOT NULL,
    weekday                     VARCHAR(20) NOT NULL,
    week_start                  DATE NOT NULL,
    biweekly_period             VARCHAR(50) NOT NULL,
    status_submitted            VARCHAR(50) NOT NULL,
    is_missed_placeholder       BOOLEAN NOT NULL,
    initiative                  TEXT,
    status_symbol               VARCHAR(10),
    initiative_status           VARCHAR(50),
    initiative_category         VARCHAR(100),
    violation_category          VARCHAR(20) NOT NULL,
    compliance_status           VARCHAR(30) NOT NULL,
    rule_violated               VARCHAR(100) NOT NULL,
    non_compliance_reason       TEXT,
    non_compliance_description  TEXT
);

CREATE INDEX idx_compliance_events_fo_key ON compliance_events(fo_key);
CREATE INDEX idx_compliance_events_report_date ON compliance_events(report_date);
CREATE INDEX idx_compliance_events_pod_group ON compliance_events(pod_group);
CREATE INDEX idx_compliance_events_compliance_status ON compliance_events(compliance_status);
