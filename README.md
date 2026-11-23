# Pod Initiative SOP — Compliance Analytics & Dashboard
**Enterprise Operational Compliance Monitoring Platform for Springer Capital Business Operations (Biz Ops)**

[![Compliance Tests](https://img.shields.io/badge/tests-17%20passed-success.svg)](#automated-testing)
[![Apache Superset](https://img.shields.io/badge/superset-v4.0%2B-blue.svg)](https://superset.apache.org/)
[![Database](https://img.shields.io/badge/database-PostgreSQL%20%7C%20SQLite-336791.svg)](#data-model)
[![Showcase Backup](https://img.shields.io/badge/showcase-HTML5%20%2F%20Chart.js-10b981.svg)](docs/index.html)
[![Compliance Standard](https://img.shields.io/badge/SOP%20Rule-Option%20B%20(R1%2BR2%2BR3)-orange.svg)](#compliance-logic)

---

## 1. Overview & Business Context

Developed during the **Artificial Intelligence & Biz Ops Internship** at **Springer Capital Investments LLC** (Aug 2026 – Nov 2026), this enterprise operational compliance monitoring platform enforces and monitors **Pod Initiative SOP v2** (effective June 2026) governing daily task assignment, monitoring, and execution across Financial Outreach (FO) Pods.

The SOP mandates:
1. Pod Managers (PMs) assign a minimum of **two initiatives** daily per FO.
2. Every FO submits a **Daily Status Update by End-of-Day (EOD)** in the Outreach Activity Chat.
3. Every reported initiative must have a completion symbol (**✅ Done**, **🟨 In Progress**, **❌ Not Done**) appended.
4. FOs update standard CRM/Cadence tasks under Operations daily (§3.4.1).

This platform ingests raw communication logs, applies automated compliance rules, computes persistent non-compliance streaks, and exposes an interactive **4-tab Apache Superset dashboard** (filterable by pod, FO, date, and status) paired with a zero-dependency **client-side showcase backup site**.

---

## 2. Key Audit Findings (Executive Summary)

*Audit Window: 28 August 2026 – 28 September 2026 (22 Business Days)*

- **Overall FO-Day Compliance Rate**: **57.6%** (53 Compliant FO-days, 39 Non-compliant FO-days).
- **Execution Completion Rate**: **80.2%** of submitted tasks are marked Done (420 Done, 48 In Progress, 56 Not Done).
- **Root Cause of Non-Compliance**: **100% of non-compliant days** are caused by **missed EOD status updates (Rule R1)**.
- **Pod Performance Disparity**:
  - `Bhushan's Internal Pod`: **87.5% compliance** (35/40 days compliant).
  - `Bhushan's POD`: **80.0% compliance** (16/20 days compliant).
  - `Alisa Outreach Activity*`: **0.0% compliance** (0/32 days compliant — Vicky Nandakumar & Alyssa Jayanti missed 16 of 16 scheduled days).

Detailed findings, risk diagnostics, and recommendations are documented in [docs/EXECUTIVE_COMPLIANCE_REPORT.md](docs/EXECUTIVE_COMPLIANCE_REPORT.md).

---

## 3. Data Pipeline & Architecture

```
Raw Data Export (| delimited, BOM, CRLF)
       │
       ▼
[ETL & Normalization] (etl/clean_load.py)
   ├── Normalise 8 FO spellings → 6 canonical specialists
   ├── Detect & isolate 39 missed-EOD placeholder rows
   ├── Apply Decision D1 (Option B) SOP Rules (R1, R2, R3)
   └── Derive bi-weekly periods & calendar dimensions
       │
       ▼
[Database Staging & Analytical Views] (sql/01_schema.sql, sql/03_views.sql)
   ├── Table: compliance_events (563 rows, initiative-grain)
   ├── View:  v_fo_day_compliance (92 rows, FO-day headline grain)
   └── View:  v_fo_miss_streak (Window functions for watchlist streaks)
       │
       ├───► [Apache Superset Production Stack] (superset/superset.db, 17 charts)
       │        ├── Tab 1: Compliance Overview
       │        ├── Tab 2: Pods & FOs
       │        ├── Tab 3: Non-compliance Detail
       │        └── Tab 4: Initiative Execution
       │        └── Bundle: superset/dashboard_export.zip
       │
       └───► [Static Client-Side Showcase Backup] (docs/index.html)
                ├── Fully interactive Chart.js visualizations
                ├── Native cross-filters (Pod, FO, Status, Period, Date)
                ├── Tab 5: Superset Architecture & Deployment Guide
                └── In-browser CSV Export & Print-ready PDF stylesheet
```

---

## 4. Compliance Logic & Rule Definitions (Decision D1 Option B)

Compliance is evaluated at two distinct grains:
- **Initiative Grain (`compliance_events`, 563 rows)**: Evaluates row-level validity and attributes specific SOP rules.
- **FO-Day Grain (`v_fo_day_compliance`, 92 rows)**: The executive compliance unit. An FO-day is **Compliant (Good)** only if *no* SOP rule is broken that day.

### SOP Testable Rules:
- **Rule R1 (EOD Status Submitted)**: FO must submit an update by EOD. If missed, row is flagged as placeholder and marked Non-compliant (**39 Violations**).
- **Rule R2 (≥ 2 Initiatives Assigned)**: When submitted, count of initiatives must be &ge; 2 (**0 Violations**, average is 9.89).
- **Rule R3 (Status Symbol Present)**: Every initiative must have a valid completion symbol (Done, In Progress, Not Done) appended (**0 Violations**).
- **Rule R4 (CRM/Cadence Task Coverage)**: Informational metric tracking daily CRM maintenance under Operations (§3.4.1) (**51 tasks logged**).

---

## 5. Repository Structure

```
├── README.md                          # Master documentation
├── COMMIT_LOG.md                      # Audit trail of all conventional commits
├── EXECUTION_PLAN.md                  # Project execution runbook and decision log
├── .gitignore                         # Environment and scratch exclusions
├── data/
│   ├── raw/                           # Immutable raw CSV input
│   └── processed/                     # Cleaned compliance_events & fo_day_compliance
├── docs/
│   ├── index.html                     # Interactive showcase page with native filters
│   ├── data.js                        # Cleaned JSON data bundle for standalone showcase
│   ├── EXECUTIVE_COMPLIANCE_REPORT.md # Biz Ops executive briefing
│   ├── DATA_PROFILE.md                # Data profile, anomaly catalog, and cleaning rules
│   └── Pod_Initiative_SOP_v2.docx     # Authoritative SOP document
├── etl/
│   ├── clean_load.py                  # Core ETL pipeline and rule derivation
│   └── test_cleaning.py               # Automated ETL cleaning test suite (7 tests)
├── sql/
│   ├── 01_schema.sql                  # PostgreSQL / SQLite compliance schema
│   ├── 02_load.sql                    # Data load script
│   └── 03_views.sql                   # Analytical views (v_fo_day_compliance, streaks)
├── superset/
│   ├── superset.db                    # Pre-configured Superset SQLite database
│   ├── compliance_data.db             # Cleaned analytical database
│   ├── dashboard_export.zip           # One-click import bundle for any Superset instance
│   ├── export/                        # Unpacked JSON/YAML chart & dashboard definitions
│   ├── superset_config.py             # Superset server configuration
│   └── README.md                      # Superset docker & setup instructions
├── tests/
│   └── test_compliance_engine.py      # Automated compliance engine test suite (10 tests)
└── scripts/
    ├── build_dashboard.py             # Programmatic dashboard & chart generator
    ├── export_dashboard_bundle.py     # Standalone dashboard bundle exporter
    └── gen_commit_log.py              # Automated commit log generator
```

---

## 6. Superset Dashboard Configuration

The Superset dashboard (**Slug:** `compliance-monitor`) contains **17 production charts** across 4 tabs:

| Tab | Slices Included | Primary Viz Types | Business Goal |
|---|---|---|---|
| **Tab 1: Compliance Overview** | Overall Compliance Rate, Compliant Days, Non-Compliant Days, Ratio Donut, Daily Trend, Bi-Weekly Trend | Big Number, Pie, Timeseries Bar, Bar | Answers: *How compliant is the organization overall?* |
| **Tab 2: Pods & FOs** | Compliance by Pod, Compliance by FO, FO Attendance Heatmap, FO Performance Scorecard | Stacked Bar, Heatmap, Table | Answers: *Who is performing and where are the gaps?* |
| **Tab 3: Non-compliance Detail** | Audit Log with Descriptions, SOP Violations by Rule, Persistent Non-Compliance Watchlist (≥ 2 Days) | Table, Bar | Answers: *What failed and what needs escalation?* |
| **Tab 4: Initiative Execution** | Status by Category, Completion Rate by FO, Daily Execution Trend, CRM Cadence Coverage | Stacked Bar, Bar, Timeseries | Answers: *Is assigned work actually getting completed?* |

### Native Filters
The dashboard features unified native cross-filters:
- **Date Range** (`report_date`)
- **Pod Group** (`pod_group`)
- **Financial Outreach (FO)** (`fo_name`)
- **Compliance Status** (`compliance_status`: Compliant / Non-compliant)
- **Bi-Weekly Period** (`biweekly_period`: P1, P2, P3)

---

## 7. Quick Start & Deployment Guide

### Option 1: View the Standalone Showcase Page
The fastest way to explore the data and visualizations without running Superset:
1. Open `docs/index.html` in any web browser.
2. Use interactive filters, switch across all 5 tabs, export filtered CSVs, or print PDF reports.

### Option 2: Run Automated Validation Tests
Run the comprehensive 17-test validation suite (covers SOP rules, canonical specialist mapping, streak window queries, and analytical view schemas):
```bash
# Run full test suite (17 passed)
pytest

# Or execute individual test suites
python -m unittest tests/test_compliance_engine.py -v
python -m unittest etl/test_cleaning.py -v
```

### Option 3: Import into Existing Apache Superset (5-Step Official Procedure)
Full visual walkthrough available in [docs/SUPERSET_IMPORT_GUIDE.md](docs/SUPERSET_IMPORT_GUIDE.md):
1. **Log in to your Apache Superset instance** (e.g., `http://localhost:8088`).
2. **Navigate to Dashboards** in the top navigation bar.
3. **Click the ⋯ (Options) menu** in the upper right corner and select **Import Dashboards**.
4. **Upload `superset/dashboard_export.zip`** from this repository and confirm passwords/database connection.
5. **The dashboard "Pod Initiative SOP — Compliance Monitor"** and all 17 charts will appear fully linked and configured.

Alternatively, execute the automated Python API import:
```bash
python scripts/import_dashboard_api.py
```

---

## 8. Authors & Governance

- **Client / Sponsor**: Springer Capital Investments LLC — Business Operations (Biz Ops)
- **Role**: Artificial Intelligence & Data Intern
- **Author**: Raunak Nayak ([GitHub](https://github.com/raunaknayak12) · [LinkedIn](https://linkedin.com/in/raunak-nayak-5b937732a))
- **Effective SOP**: Pod Initiative SOP v2 (June 2026)
- **License**: Internal Biz Ops Analytics — Springer Capital Investments LLC
