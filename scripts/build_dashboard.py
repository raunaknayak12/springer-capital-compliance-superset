"""
Superset Dashboard Builder Script
Creates all charts and assembles the Pod Initiative SOP Compliance Dashboard
programmatically via the Superset Python models.

Dataset IDs:
  1 = compliance_events (row-grain, 563 rows)
  2 = v_fo_day_compliance (FO-day grain, 92 rows)
"""
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')


os.environ["SUPERSET_CONFIG_PATH"] = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "superset", "superset_config.py")
)

from superset.app import create_app
app = create_app()

with app.app_context():
    from superset import db
    from superset.models.slice import Slice
    from superset.models.dashboard import Dashboard

    EVENTS_DS_ID = 1   # compliance_events
    FODAY_DS_ID  = 2   # v_fo_day_compliance

    def create_chart(name, viz_type, datasource_id, params, description=""):
        existing = db.session.query(Slice).filter_by(slice_name=name).first()
        if existing:
            existing.params = json.dumps(params)
            existing.viz_type = viz_type
            print(f"  Updated chart: {name}")
            return existing
        chart = Slice(
            slice_name=name,
            viz_type=viz_type,
            datasource_type="table",
            datasource_id=datasource_id,
            params=json.dumps(params),
            description=description,
        )
        db.session.add(chart)
        db.session.flush()
        print(f"  Created chart: {name} (id={chart.id})")
        return chart

    charts = {}

    # =====================================================================
    # TAB 1 — Compliance Overview
    # =====================================================================
    print("\n=== Tab 1: Compliance Overview ===")

    # 1. Overall Compliance Rate — Big Number
    charts["compliance_rate"] = create_chart(
        "Overall Compliance Rate",
        "big_number_total",
        FODAY_DS_ID,
        {
            "metric": {"label": "Compliance Rate %", "expressionType": "SIMPLE", "aggregate": "MAX", "column": None, "sqlExpression": "ROUND(SUM(CASE WHEN compliance_status = 'Compliant' THEN 1.0 ELSE 0.0 END) / COUNT(*) * 100, 1)"},
            "adhoc_filters": [],
            "header_font_size": 0.4,
            "subheader_font_size": 0.15,
            "y_axis_format": ".1f",
            "header_format_selector": True,
        },
    )

    # 2. Compliant FO-Days — Big Number
    charts["compliant_count"] = create_chart(
        "Compliant FO-Days",
        "big_number_total",
        FODAY_DS_ID,
        {
            "metric": {"label": "Compliant Days", "expressionType": "SIMPLE", "aggregate": "MAX", "column": None, "sqlExpression": "SUM(CASE WHEN compliance_status = 'Compliant' THEN 1 ELSE 0 END)"},
            "adhoc_filters": [],
            "header_font_size": 0.4,
            "subheader_font_size": 0.15,
        },
    )

    # 3. Non-compliant FO-Days — Big Number
    charts["noncompliant_count"] = create_chart(
        "Non-compliant FO-Days",
        "big_number_total",
        FODAY_DS_ID,
        {
            "metric": {"label": "Non-Compliant Days", "expressionType": "SIMPLE", "aggregate": "MAX", "column": None, "sqlExpression": "SUM(CASE WHEN compliance_status = 'Non-compliant' THEN 1 ELSE 0 END)"},
            "adhoc_filters": [],
            "header_font_size": 0.4,
            "subheader_font_size": 0.15,
        },
    )

    # 4. Compliance vs Non-compliance — Donut / Pie
    charts["compliance_donut"] = create_chart(
        "Compliance vs Non-compliance",
        "pie",
        FODAY_DS_ID,
        {
            "groupby": ["compliance_status"],
            "metric": "count",
            "donut": True,
            "show_labels": True,
            "label_type": "key_percent",
            "color_scheme": "supersetColors",
            "adhoc_filters": [],
        },
    )

    # 5. Daily Compliance Trend — Mixed bar+line (echarts_timeseries_bar)
    charts["daily_trend"] = create_chart(
        "Daily Compliance Trend",
        "echarts_timeseries_bar",
        FODAY_DS_ID,
        {
            "x_axis": "report_date",
            "time_grain_sqla": "P1D",
            "metrics": ["count"],
            "groupby": ["compliance_status"],
            "order_desc": True,
            "stack": "Stack",
            "show_legend": True,
            "color_scheme": "supersetColors",
            "adhoc_filters": [],
        },
    )

    # 6. Bi-weekly Compliance — Bar
    charts["biweekly_bar"] = create_chart(
        "Bi-weekly Compliance (SOP §4.1)",
        "dist_bar",
        FODAY_DS_ID,
        {
            "groupby": ["biweekly_period"],
            "columns": ["compliance_status"],
            "metrics": ["count"],
            "row_limit": 100,
            "color_scheme": "supersetColors",
            "show_legend": True,
            "adhoc_filters": [],
        },
    )

    # =====================================================================
    # TAB 2 — Pods & FOs
    # =====================================================================
    print("\n=== Tab 2: Pods & FOs ===")

    # 7. Compliance by Pod
    charts["pod_bar"] = create_chart(
        "Compliance Status by Pod",
        "dist_bar",
        FODAY_DS_ID,
        {
            "groupby": ["pod_group"],
            "columns": ["compliance_status"],
            "metrics": ["count"],
            "row_limit": 100,
            "color_scheme": "supersetColors",
            "show_legend": True,
            "adhoc_filters": [],
        },
    )

    # 8. Compliance by FO
    charts["fo_bar"] = create_chart(
        "Compliance Status by FO",
        "dist_bar",
        FODAY_DS_ID,
        {
            "groupby": ["fo_name"],
            "columns": ["compliance_status"],
            "metrics": ["count"],
            "row_limit": 100,
            "color_scheme": "supersetColors",
            "show_legend": True,
            "adhoc_filters": [],
        },
    )

    # 9. FO × Date Heatmap
    charts["heatmap"] = create_chart(
        "FO × Date Compliance Heatmap",
        "heatmap",
        FODAY_DS_ID,
        {
            "all_columns_x": "report_date",
            "all_columns_y": "fo_name",
            "metric": "count",
            "linear_color_scheme": "superset_seq_1",
            "adhoc_filters": [],
        },
    )

    # 10. FO Scorecard Table
    charts["fo_scorecard"] = create_chart(
        "FO Performance Scorecard",
        "table",
        FODAY_DS_ID,
        {
            "groupby": ["fo_name", "pod_group"],
            "metrics": [
                "count",
                {"label": "Compliant Days", "expressionType": "SQL", "sqlExpression": "SUM(CASE WHEN compliance_status = 'Compliant' THEN 1 ELSE 0 END)"},
                {"label": "Non-Compliant Days", "expressionType": "SQL", "sqlExpression": "SUM(CASE WHEN compliance_status = 'Non-compliant' THEN 1 ELSE 0 END)"},
                {"label": "Compliance %", "expressionType": "SQL", "sqlExpression": "ROUND(SUM(CASE WHEN compliance_status = 'Compliant' THEN 1.0 ELSE 0.0 END) / COUNT(*) * 100, 1)"},
                {"label": "Total Initiatives", "expressionType": "SQL", "sqlExpression": "SUM(initiatives_reported)"},
                {"label": "Done Rate %", "expressionType": "SQL", "sqlExpression": "ROUND(SUM(done) * 1.0 / MAX(1, SUM(initiatives_reported)) * 100, 1)"},
            ],
            "row_limit": 100,
            "include_search": True,
            "adhoc_filters": [],
        },
    )

    # =====================================================================
    # TAB 3 — Non-compliance Detail
    # =====================================================================
    print("\n=== Tab 3: Non-compliance Detail ===")

    # 11. Non-compliance Audit Log
    charts["audit_log"] = create_chart(
        "Non-compliance Audit Log",
        "table",
        EVENTS_DS_ID,
        {
            "query_mode": "raw",
            "all_columns": ["id", "report_date", "fo_name", "pod_group", "rule_violated", "non_compliance_reason", "non_compliance_description"],
            "row_limit": 500,
            "include_search": True,
            "adhoc_filters": [
                {
                    "clause": "WHERE",
                    "comparator": "Non-compliant",
                    "expressionType": "SIMPLE",
                    "operator": "==",
                    "subject": "compliance_status",
                    "filterOptionName": "filter_compliance_status_noncompliant",
                }
            ],
        },
    )

    # 12. Violations by SOP Rule
    charts["violations_bar"] = create_chart(
        "Violations by SOP Rule",
        "dist_bar",
        FODAY_DS_ID,
        {
            "groupby": ["rule_violated"],
            "metrics": ["count"],
            "row_limit": 100,
            "color_scheme": "supersetColors",
            "adhoc_filters": [
                {
                    "clause": "WHERE",
                    "comparator": "Non-compliant",
                    "expressionType": "SIMPLE",
                    "operator": "==",
                    "subject": "compliance_status",
                    "filterOptionName": "filter_violations_nc",
                }
            ],
        },
    )

    # 13. Watchlist — consecutive missed
    charts["watchlist"] = create_chart(
        "Watchlist: Persistent Non-Compliance (≥ 2 Days)",
        "table",
        FODAY_DS_ID,
        {
            "query_mode": "raw",
            "all_columns": ["fo_name", "pod_group", "report_date", "rule_violated", "eod_missed"],
            "row_limit": 200,
            "include_search": True,
            "adhoc_filters": [
                {
                    "clause": "WHERE",
                    "comparator": "Non-compliant",
                    "expressionType": "SIMPLE",
                    "operator": "==",
                    "subject": "compliance_status",
                    "filterOptionName": "filter_watchlist_nc",
                }
            ],
            "order_desc": True,
            "orderby": [["report_date", False]],
        },
    )

    # =====================================================================
    # TAB 4 — Initiative Execution
    # =====================================================================
    print("\n=== Tab 4: Initiative Execution ===")

    # 14. Initiative Status by Category — Stacked Bar
    charts["initiative_category"] = create_chart(
        "Initiative Status by Category",
        "dist_bar",
        EVENTS_DS_ID,
        {
            "groupby": ["initiative_category"],
            "columns": ["initiative_status"],
            "metrics": ["count"],
            "row_limit": 100,
            "color_scheme": "supersetColors",
            "show_legend": True,
            "adhoc_filters": [
                {
                    "clause": "WHERE",
                    "comparator": "0",
                    "expressionType": "SIMPLE",
                    "operator": "==",
                    "subject": "is_missed_placeholder",
                    "filterOptionName": "filter_not_placeholder",
                }
            ],
        },
    )

    # 15. Completion Rate by FO — Bar
    charts["fo_completion"] = create_chart(
        "Initiative Completion Rate by FO",
        "dist_bar",
        EVENTS_DS_ID,
        {
            "groupby": ["fo_name"],
            "metrics": [
                {"label": "Completion Rate %", "expressionType": "SQL", "sqlExpression": "ROUND(SUM(CASE WHEN initiative_status = 'Done' THEN 1.0 ELSE 0.0 END) / COUNT(*) * 100, 1)"},
            ],
            "row_limit": 100,
            "color_scheme": "supersetColors",
            "adhoc_filters": [
                {
                    "clause": "WHERE",
                    "comparator": "0",
                    "expressionType": "SIMPLE",
                    "operator": "==",
                    "subject": "is_missed_placeholder",
                    "filterOptionName": "filter_not_placeholder_2",
                }
            ],
        },
    )

    # 16. Daily Initiative Trend
    charts["daily_initiative"] = create_chart(
        "Daily Initiative Status Trend",
        "echarts_timeseries_bar",
        EVENTS_DS_ID,
        {
            "x_axis": "report_date",
            "time_grain_sqla": "P1D",
            "metrics": ["count"],
            "groupby": ["initiative_status"],
            "stack": "Stack",
            "show_legend": True,
            "color_scheme": "supersetColors",
            "adhoc_filters": [
                {
                    "clause": "WHERE",
                    "comparator": "0",
                    "expressionType": "SIMPLE",
                    "operator": "==",
                    "subject": "is_missed_placeholder",
                    "filterOptionName": "filter_not_placeholder_3",
                }
            ],
        },
    )

    # 17. CRM/Cadence Coverage — Big Number
    charts["crm_coverage"] = create_chart(
        "Standard CRM/Cadence Coverage",
        "big_number_total",
        EVENTS_DS_ID,
        {
            "metric": "count",
            "adhoc_filters": [
                {
                    "clause": "WHERE",
                    "comparator": "0",
                    "expressionType": "SIMPLE",
                    "operator": "==",
                    "subject": "is_missed_placeholder",
                    "filterOptionName": "filter_not_placeholder_4",
                },
                {
                    "clause": "WHERE",
                    "comparator": "%crm%",
                    "expressionType": "SIMPLE",
                    "operator": "ILIKE",
                    "subject": "initiative",
                    "filterOptionName": "filter_crm",
                }
            ],
            "header_font_size": 0.4,
            "subheader_font_size": 0.15,
        },
    )

    db.session.flush()

    # =====================================================================
    # DASHBOARD ASSEMBLY
    # =====================================================================
    print("\n=== Assembling Dashboard ===")

    all_charts = list(charts.values())
    chart_ids = {name: c.id for name, c in charts.items()}

    # Build layout with 4 tabs
    position_json = {
        "DASHBOARD_VERSION_KEY": "v2",
        "ROOT_ID": {"children": ["TABS-main"], "id": "ROOT_ID", "type": "ROOT"},
        "TABS-main": {
            "children": ["TAB-overview", "TAB-pods", "TAB-violations", "TAB-initiatives"],
            "id": "TABS-main",
            "type": "TABS",
            "parents": ["ROOT_ID"],
        },
        # ---------- TAB 1: Compliance Overview ----------
        "TAB-overview": {
            "children": ["ROW-ov-kpis", "ROW-ov-charts", "ROW-ov-trend"],
            "id": "TAB-overview",
            "type": "TAB",
            "parents": ["ROOT_ID", "TABS-main"],
            "meta": {"text": "📊 Compliance Overview"},
        },
        "ROW-ov-kpis": {
            "children": [f"CHART-{chart_ids['compliance_rate']}", f"CHART-{chart_ids['compliant_count']}", f"CHART-{chart_ids['noncompliant_count']}"],
            "id": "ROW-ov-kpis",
            "type": "ROW",
            "parents": ["ROOT_ID", "TABS-main", "TAB-overview"],
            "meta": {"background": "BACKGROUND_TRANSPARENT"},
        },
        "ROW-ov-charts": {
            "children": [f"CHART-{chart_ids['compliance_donut']}", f"CHART-{chart_ids['biweekly_bar']}"],
            "id": "ROW-ov-charts",
            "type": "ROW",
            "parents": ["ROOT_ID", "TABS-main", "TAB-overview"],
            "meta": {"background": "BACKGROUND_TRANSPARENT"},
        },
        "ROW-ov-trend": {
            "children": [f"CHART-{chart_ids['daily_trend']}"],
            "id": "ROW-ov-trend",
            "type": "ROW",
            "parents": ["ROOT_ID", "TABS-main", "TAB-overview"],
            "meta": {"background": "BACKGROUND_TRANSPARENT"},
        },
        # ---------- TAB 2: Pods & FOs ----------
        "TAB-pods": {
            "children": ["ROW-pd-bars", "ROW-pd-heat", "ROW-pd-score"],
            "id": "TAB-pods",
            "type": "TAB",
            "parents": ["ROOT_ID", "TABS-main"],
            "meta": {"text": "👥 Pods & FOs"},
        },
        "ROW-pd-bars": {
            "children": [f"CHART-{chart_ids['pod_bar']}", f"CHART-{chart_ids['fo_bar']}"],
            "id": "ROW-pd-bars",
            "type": "ROW",
            "parents": ["ROOT_ID", "TABS-main", "TAB-pods"],
        },
        "ROW-pd-heat": {
            "children": [f"CHART-{chart_ids['heatmap']}"],
            "id": "ROW-pd-heat",
            "type": "ROW",
            "parents": ["ROOT_ID", "TABS-main", "TAB-pods"],
        },
        "ROW-pd-score": {
            "children": [f"CHART-{chart_ids['fo_scorecard']}"],
            "id": "ROW-pd-score",
            "type": "ROW",
            "parents": ["ROOT_ID", "TABS-main", "TAB-pods"],
        },
        # ---------- TAB 3: Non-compliance Detail ----------
        "TAB-violations": {
            "children": ["ROW-nc-top", "ROW-nc-audit"],
            "id": "TAB-violations",
            "type": "TAB",
            "parents": ["ROOT_ID", "TABS-main"],
            "meta": {"text": "⚠️ Non-compliance Detail"},
        },
        "ROW-nc-top": {
            "children": [f"CHART-{chart_ids['violations_bar']}", f"CHART-{chart_ids['watchlist']}"],
            "id": "ROW-nc-top",
            "type": "ROW",
            "parents": ["ROOT_ID", "TABS-main", "TAB-violations"],
        },
        "ROW-nc-audit": {
            "children": [f"CHART-{chart_ids['audit_log']}"],
            "id": "ROW-nc-audit",
            "type": "ROW",
            "parents": ["ROOT_ID", "TABS-main", "TAB-violations"],
        },
        # ---------- TAB 4: Initiative Execution ----------
        "TAB-initiatives": {
            "children": ["ROW-in-kpis", "ROW-in-charts", "ROW-in-trend"],
            "id": "TAB-initiatives",
            "type": "TAB",
            "parents": ["ROOT_ID", "TABS-main"],
            "meta": {"text": "🎯 Initiative Execution"},
        },
        "ROW-in-kpis": {
            "children": [f"CHART-{chart_ids['crm_coverage']}"],
            "id": "ROW-in-kpis",
            "type": "ROW",
            "parents": ["ROOT_ID", "TABS-main", "TAB-initiatives"],
        },
        "ROW-in-charts": {
            "children": [f"CHART-{chart_ids['initiative_category']}", f"CHART-{chart_ids['fo_completion']}"],
            "id": "ROW-in-charts",
            "type": "ROW",
            "parents": ["ROOT_ID", "TABS-main", "TAB-initiatives"],
        },
        "ROW-in-trend": {
            "children": [f"CHART-{chart_ids['daily_initiative']}"],
            "id": "ROW-in-trend",
            "type": "ROW",
            "parents": ["ROOT_ID", "TABS-main", "TAB-initiatives"],
        },
    }

    # Add CHART entries
    for name, chart in charts.items():
        cid = chart.id
        key = f"CHART-{cid}"
        position_json[key] = {
            "children": [],
            "id": key,
            "type": "CHART",
            "meta": {
                "chartId": cid,
                "width": 4,
                "height": 50,
                "sliceName": chart.slice_name,
            },
        }

    # Adjust widths for specific charts
    # KPI cards should be narrower (width=4 each in a row of 3)
    for kpi_key in ["compliance_rate", "compliant_count", "noncompliant_count"]:
        k = f"CHART-{chart_ids[kpi_key]}"
        position_json[k]["meta"]["width"] = 4
        position_json[k]["meta"]["height"] = 30

    # Big number CRM coverage
    k = f"CHART-{chart_ids['crm_coverage']}"
    position_json[k]["meta"]["width"] = 4
    position_json[k]["meta"]["height"] = 30

    # Half-width charts
    for half_key in ["compliance_donut", "biweekly_bar", "pod_bar", "fo_bar", "violations_bar", "watchlist", "initiative_category", "fo_completion"]:
        k = f"CHART-{chart_ids[half_key]}"
        position_json[k]["meta"]["width"] = 6
        position_json[k]["meta"]["height"] = 50

    # Full-width charts
    for full_key in ["daily_trend", "heatmap", "fo_scorecard", "audit_log", "daily_initiative"]:
        k = f"CHART-{chart_ids[full_key]}"
        position_json[k]["meta"]["width"] = 12
        position_json[k]["meta"]["height"] = 50

    # Create or update the dashboard
    dash_name = "Pod Initiative SOP — Compliance Monitor"
    dashboard = db.session.query(Dashboard).filter_by(dashboard_title=dash_name).first()
    if not dashboard:
        dashboard = Dashboard(
            dashboard_title=dash_name,
            slug="compliance-monitor",
            published=True,
        )
        db.session.add(dashboard)

    dashboard.position_json = json.dumps(position_json)
    dashboard.slices = all_charts
    dashboard.json_metadata = json.dumps({
        "timed_refresh_immune_slices": [],
        "expanded_slices": {},
        "refresh_frequency": 0,
        "default_filters": "{}",
        "color_scheme": "supersetColors",
        "label_colors": {
            "Compliant": "#10b981",
            "Non-compliant": "#ef4444",
            "Good": "#10b981",
            "Bad": "#ef4444",
            "Done": "#10b981",
            "In Progress": "#f59e0b",
            "Not Done": "#ef4444",
        },
        "cross_filters_enabled": True,
        "native_filter_configuration": [
            {
                "id": "FILTER-pod",
                "name": "Pod Group",
                "filterType": "filter_select",
                "targets": [{"column": {"name": "pod_group"}, "datasetId": FODAY_DS_ID}],
                "defaultDataMask": {"filterState": {}},
                "controlValues": {"enableEmptyFilter": False, "multiSelect": True},
                "scope": {"rootPath": ["ROOT_ID"], "excluded": []},
            },
            {
                "id": "FILTER-fo",
                "name": "Financial Outreach (FO)",
                "filterType": "filter_select",
                "targets": [{"column": {"name": "fo_name"}, "datasetId": FODAY_DS_ID}],
                "defaultDataMask": {"filterState": {}},
                "controlValues": {"enableEmptyFilter": False, "multiSelect": True},
                "scope": {"rootPath": ["ROOT_ID"], "excluded": []},
            },
            {
                "id": "FILTER-status",
                "name": "Compliance Status",
                "filterType": "filter_select",
                "targets": [{"column": {"name": "compliance_status"}, "datasetId": FODAY_DS_ID}],
                "defaultDataMask": {"filterState": {}},
                "controlValues": {"enableEmptyFilter": False, "multiSelect": True},
                "scope": {"rootPath": ["ROOT_ID"], "excluded": []},
            },
            {
                "id": "FILTER-period",
                "name": "Bi-weekly Period",
                "filterType": "filter_select",
                "targets": [{"column": {"name": "biweekly_period"}, "datasetId": FODAY_DS_ID}],
                "defaultDataMask": {"filterState": {}},
                "controlValues": {"enableEmptyFilter": False, "multiSelect": True},
                "scope": {"rootPath": ["ROOT_ID"], "excluded": []},
            },
            {
                "id": "FILTER-date",
                "name": "Report Date",
                "filterType": "filter_time",
                "targets": [{"datasetId": FODAY_DS_ID}],
                "defaultDataMask": {"filterState": {}},
                "scope": {"rootPath": ["ROOT_ID"], "excluded": []},
            },
        ],
    })

    db.session.commit()
    print(f"\nDashboard created/updated: '{dash_name}' (id={dashboard.id})")
    print(f"Total charts: {len(all_charts)}")
    print(f"Access at: http://localhost:8088/superset/dashboard/{dashboard.id}/")
    print("\n=== ALL DONE ===")
