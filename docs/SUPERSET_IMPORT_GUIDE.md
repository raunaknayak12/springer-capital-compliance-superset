# Apache Superset Dashboard Deployment & Import Guide
**Springer Capital — Business Operations (Biz Ops)**  
**Standard Dashboard:** Pod Initiative SOP — Compliance Monitor (`compliance-monitor`)

---

## The 5-Step Official Import Procedure

Follow this runbook to import the compliance analytics dashboard, all 17 charts, native filters, and analytical datasets into any Apache Superset instance.

```
┌────────────────────────────────────────────────────────────────────────┐
│                        5-STEP DEPLOYMENT RUNBOOK                       │
├─────────────┬──────────────────────────────────────────────────────────┤
│ Step 1      │ Log in to Apache Superset (e.g. http://localhost:8088)   │
│ Step 2      │ Navigate to Dashboards in the top navigation bar         │
│ Step 3      │ Click the ⋯ (Options) menu & select "Import Dashboards"  │
│ Step 4      │ Upload superset/dashboard_export.zip from this repo      │
│ Step 5      │ Dashboard & all 17 charts appear fully linked & live     │
└─────────────┴──────────────────────────────────────────────────────────┘
```

---

### Step 1: Log in to Apache Superset
1. Open your web browser and navigate to your running Apache Superset instance:
   - **Local Default URL:** `http://localhost:8088`
   - If using remote or staging, use your organization's custom domain (e.g., `https://superset.internal.springercapital.com`).
2. Enter your authorized Biz Ops or administrative credentials.
3. Confirm that you have administrative or editor permissions to import dashboards and datasets.

---

### Step 2: Navigate to Dashboards
1. Look at the primary global navigation bar across the top of the interface.
2. Click on **Dashboards**.
3. You will arrive at the centralized Dashboards inventory page (`/dashboard/list/`).

---

### Step 3: Click Options Menu & Select Import
1. In the upper-right corner of the Dashboards list view, locate the **⋯ (Options / More)** menu button (next to the `+ DASHBOARD` button).
2. Click **⋯ (Options)** to open the dropdown menu.
3. Select **Import Dashboards**.
4. An import dialog modal titled *"Import Dashboards"* will open on your screen.

---

### Step 4: Upload Bundle ZIP & Confirm Database Connection
1. In the upload dialog, click **Choose File** (or drag and drop).
2. Select the pre-compiled export bundle located in this repository:
   ```
   superset/dashboard_export.zip
   ```
3. If your Apache Superset instance requires database password confirmation:
   - Enter your target PostgreSQL or SQLite database password for `compliance_db`.
   - Confirm overwrite if an older version of the compliance dashboard is already present.
4. Click **Import**.

---

### Step 5: Dashboard and All 17 Charts Fully Linked & Configured
1. Once upload completes, Superset displays a green confirmation notification: *"Dashboards imported successfully"*.
2. Open the dashboard titled:
   **"Pod Initiative SOP — Compliance Monitor"** (slug: `compliance-monitor`).
3. Verify that all 4 functional tabs are present with active native filters:
   - **Tab 1: Compliance Overview** (Overall rate, Compliant days, Non-compliant days, Donut, Daily trend, Bi-weekly periods)
   - **Tab 2: Pods & FOs** (Pod breakdown, FO breakdown, Attendance heatmap, Scorecard)
   - **Tab 3: Non-compliance Detail** (Audit log, SOP violations by rule, Persistent watchlist)
   - **Tab 4: Initiative Execution** (Category status, FO completion rates, Daily trend, CRM hygiene)
4. Confirm cross-filters (Date, Pod Group, FO, Compliance Status) dynamically filter all charts.

---

## Programmatic CLI & REST API Import

As an alternative to the web UI, you can execute the import automatically using the included Python automation utility:

```bash
# Execute automated API import
python scripts/import_dashboard_api.py
```

Or using the Apache Superset CLI:
```bash
superset import-dashboards -p superset/dashboard_export.zip -u Intern_Management
```

---

## Verifying Bundle Integrity

To test that `superset/dashboard_export.zip` is complete and valid:
```bash
python -m unittest tests/test_compliance_engine.py -k test_08_export_bundle_integrity
```
*Expected result: 17 charts, datasets, database, and dashboard verified.*
