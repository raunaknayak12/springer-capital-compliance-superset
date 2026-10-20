# Apache Superset Setup & Dashboard Guide

## 1. Database Connection
- **Database Engine**: PostgreSQL
- **Connection URI Format**:
  ```text
  postgresql+psycopg2://<user>:<password>@<host>:<port>/compliance
  ```
  *(For local docker container: `postgresql+psycopg2://superset:superset@db:5432/compliance`)*

## 2. Analytical Datasets & Metrics

### Dataset 1: `v_fo_day_compliance` (Headline Unit: FO-Day)
- **Primary Metric**: Compliance Rate
  - SQL: `ROUND((COUNT(*) FILTER (WHERE compliance_status = 'Compliant')::NUMERIC / COUNT(*)) * 100, 1)`
- **Count Compliant**:
  - SQL: `COUNT(*) FILTER (WHERE compliance_status = 'Compliant')`
- **Count Non-compliant**:
  - SQL: `COUNT(*) FILTER (WHERE compliance_status = 'Non-compliant')`
- **Dimensions**: `fo_name`, `pod_group`, `report_date`, `weekday`, `week_start`, `biweekly_period`, `compliance_status`, `rule_violated`

### Dataset 2: `compliance_events` (Granular Unit: Individual Initiatives)
- **Filters applied**: `NOT is_missed_placeholder` (excludes 39 placeholders from initiative counts)
- **Completion Rate**:
  - SQL: `ROUND((COUNT(*) FILTER (WHERE initiative_status = 'Done')::NUMERIC / NULLIF(COUNT(*) FILTER (WHERE NOT is_missed_placeholder), 0)) * 100, 1)`
- **Dimensions**: `fo_name`, `pod_group`, `initiative_category`, `initiative_status`, `report_date`, `status_symbol`

### Dataset 3: `v_fo_miss_streak` (Operational Watchlist)
- **Filters**: `consecutive_missed_days >= 2`
- **Columns**: `fo_name`, `pod_group`, `streak_start_date`, `streak_end_date`, `consecutive_missed_days`

---

## 3. Dashboard Structure: "Pod Initiative SOP — Compliance Monitor"

### Tab 1 — Compliance Overview
1. **Overall Compliance Rate** (Big Number): 57.6% (53 / 92 FO-Days)
2. **Compliant FO-Days** (Big Number): 53
3. **Non-compliant FO-Days** (Big Number): 39
4. **Compliance vs Non-compliance** (Donut Chart): 57.6% Compliant vs 42.4% Non-compliant
5. **Daily Compliance Trend** (Stacked Bar + Rate Line): Daily compliance count over time
6. **Bi-weekly Compliance** (Bar Chart): P1 (75.0%), P2 (43.8%), P3 (66.7%)

### Tab 2 — Pods & FOs
1. **Compliant vs Non-compliant by Pod** (Horizontal Stacked Bar)
2. **Compliant vs Non-compliant by FO** (Horizontal Stacked Bar)
3. **FO × Date Compliance Heatmap** (Green = Compliant, Red = Non-compliant)
4. **FO Performance Scorecard** (Table with sorting and pagination)

### Tab 3 — Non-compliance Detail
1. **Non-compliance Audit Log** (Detailed Table with search: Date, FO, Pod, Rule, Reason, Description)
2. **Violations by SOP Rule** (Bar Chart: R1 Missed EOD accounted for 100% of non-compliance events)
3. **Operational Watchlist: Persistent Non-compliance (≥ 2 days)** (Table)

### Tab 4 — Initiative Execution
1. **Initiative Status Breakdown by Category** (Stacked Bar: Operations, Outreach, Initiative, Uncategorised)
2. **Initiative Completion Rate by FO** (Bar Chart)
3. **Daily Initiative Completion Trend** (Line Chart)
4. **Standard CRM/Cadence Coverage** (Big Number / KPI)

---

## 4. Native Filters Configuration
Cross-filtering enabled on:
- `Report Date Range` (`report_date`)
- `Pod Group` (`pod_group`)
- `Financial Outreach Staff (FO)` (`fo_name`)
- `Compliance Status` (`compliance_status`)
- `Bi-weekly Period` (`biweekly_period`)
- `Initiative Category` (`initiative_category`)
- `Initiative Status` (`initiative_status`)
