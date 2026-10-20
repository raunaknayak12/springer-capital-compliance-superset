# Pod Initiative SOP — Compliance Dashboard in Apache Superset

An enterprise compliance analytics platform and operational monitoring dashboard built for **Springer Capital Business Operations (Biz Ops)**. Tracks daily adherence to the *Pod Initiative SOP v2* across Financial Outreach (FO) pods, identifying compliance vs non-compliance, operational bottlenecks, and risk escalation.

## Overview
- **Client / Domain**: Springer Capital — Business Operations (Biz Ops)
- **Standard**: Pod Initiative SOP v2 (Effective June 2026)
- **Primary Tooling**: Apache Superset, PostgreSQL, Python (pandas), Chart.js
- **Audience**: Biz Ops Leadership, Pod Managers (PMs), Operations Analysts

## Repository Structure
```
├── README.md
├── COMMIT_LOG.md
├── EXECUTION_PLAN.md
├── docs/                        # SOP, data profile, showcase backup page
├── data/
│   ├── raw/                    # Original dataset (immutable)
│   └── processed/              # Cleaned and enriched dataset
├── etl/                        # Data cleaning, normalization, and validation
├── sql/                        # Schema, staging, and analytical views
├── superset/                   # Dashboard assets, configs, and export bundles
└── scripts/                    # Automation utilities
```

## Quick Start
1. **ETL & Validation**:
   ```bash
   python etl/clean_load.py
   python etl/test_cleaning.py
   ```
2. **Database & Superset Setup**: See [superset/README.md](file:///c:/Users/Raunak/OneDrive/Desktop/Compliance%20Report%20Springer%20Capital/superset/README.md)
3. **Showcase Backup Site**: Open [docs/index.html](file:///c:/Users/Raunak/OneDrive/Desktop/Compliance%20Report%20Springer%20Capital/docs/index.html) in any modern browser.
