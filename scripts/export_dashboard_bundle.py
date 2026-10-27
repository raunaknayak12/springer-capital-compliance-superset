"""
Superset Dashboard Exporter
Extracts dashboard, charts, datasets, and configurations from superset/superset.db
and creates a standard Superset importable bundle (.zip and unpacked assets).
Uses Python standard library (sqlite3, json, zipfile) with no external dependencies.
"""
import os
import sys
import json
import sqlite3
import zipfile
import uuid
from datetime import datetime

def export_bundle():
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    db_path = os.path.join(base_dir, "superset", "superset.db")
    export_dir = os.path.join(base_dir, "superset", "export")
    zip_path = os.path.join(base_dir, "superset", "dashboard_export.zip")

    if not os.path.exists(db_path):
        print(f"Error: {db_path} not found.")
        sys.exit(1)

    os.makedirs(os.path.join(export_dir, "dashboards"), exist_ok=True)
    os.makedirs(os.path.join(export_dir, "charts"), exist_ok=True)
    os.makedirs(os.path.join(export_dir, "datasets"), exist_ok=True)
    os.makedirs(os.path.join(export_dir, "databases"), exist_ok=True)

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    # 1. Export Databases
    cur.execute("SELECT * FROM dbs")
    dbs = cur.fetchall()
    db_map = {}
    for d in dbs:
        db_uuid = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"db-{d['id']}"))
        db_map[d['id']] = db_uuid
        db_filename = f"database_{d['id']}.json"
        db_data = {
            "version": "1.0.0",
            "database_name": d['database_name'],
            "sqlalchemy_uri": d['sqlalchemy_uri'],
            "uuid": db_uuid,
            "extra": json.loads(d['extra']) if d['extra'] else {}
        }
        with open(os.path.join(export_dir, "databases", db_filename), "w", encoding="utf-8") as f:
            json.dump(db_data, f, indent=2)
        print(f"Exported Database: {d['database_name']}")

    # 2. Export Datasets (Tables)
    cur.execute("SELECT * FROM tables")
    tables = cur.fetchall()
    dataset_map = {}
    for t in tables:
        ds_uuid = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"dataset-{t['id']}"))
        dataset_map[t['id']] = ds_uuid
        
        # Fetch columns
        cur.execute("SELECT * FROM table_columns WHERE table_id = ?", (t['id'],))
        cols = cur.fetchall()
        col_list = [{
            "column_name": c['column_name'],
            "type": c['type'],
            "is_dttm": bool(c['is_dttm']),
            "filterable": bool(c['filterable']),
            "groupby": bool(c['groupby'])
        } for c in cols]

        # Fetch metrics
        cur.execute("SELECT * FROM sql_metrics WHERE table_id = ?", (t['id'],))
        metrics = cur.fetchall()
        metric_list = [{
            "metric_name": m['metric_name'],
            "expression": m['expression'],
            "metric_type": m['metric_type'],
            "description": m['description']
        } for m in metrics]

        ds_data = {
            "version": "1.0.0",
            "table_name": t['table_name'],
            "sql": t['sql'],
            "database_uuid": db_map.get(t['database_id']),
            "uuid": ds_uuid,
            "columns": col_list,
            "metrics": metric_list
        }
        ds_filename = f"{t['table_name']}.json"
        with open(os.path.join(export_dir, "datasets", ds_filename), "w", encoding="utf-8") as f:
            json.dump(ds_data, f, indent=2)
        print(f"Exported Dataset: {t['table_name']} ({len(col_list)} cols, {len(metric_list)} metrics)")

    # 3. Export Charts (Slices)
    cur.execute("SELECT * FROM slices")
    slices = cur.fetchall()
    chart_map = {}
    for s in slices:
        chart_uuid = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"slice-{s['id']}"))
        chart_map[s['id']] = chart_uuid
        
        # Clean params
        params = json.loads(s['params']) if s['params'] else {}
        
        chart_data = {
            "version": "1.0.0",
            "slice_name": s['slice_name'],
            "viz_type": s['viz_type'],
            "dataset_uuid": dataset_map.get(s['datasource_id']),
            "uuid": chart_uuid,
            "description": s['description'],
            "params": params
        }
        # Safe filename
        safe_name = "".join(c if c.isalnum() or c in "._- " else "_" for c in s['slice_name']).strip().replace(" ", "_")
        chart_filename = f"{safe_name}_{s['id']}.json"
        with open(os.path.join(export_dir, "charts", chart_filename), "w", encoding="utf-8") as f:
            json.dump(chart_data, f, indent=2)
    print(f"Exported {len(slices)} Charts.")

    # 4. Export Dashboards
    cur.execute("SELECT * FROM dashboards")
    dashboards = cur.fetchall()
    for d in dashboards:
        dash_uuid = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"dash-{d['id']}"))
        pos_json = json.loads(d['position_json']) if d['position_json'] else {}
        meta_json = json.loads(d['json_metadata']) if d['json_metadata'] else {}

        dash_data = {
            "version": "1.0.0",
            "dashboard_title": d['dashboard_title'],
            "description": d['description'],
            "slug": d['slug'],
            "uuid": dash_uuid,
            "position": pos_json,
            "metadata": meta_json
        }
        safe_title = "".join(c if c.isalnum() or c in "._- " else "_" for c in d['dashboard_title']).strip().replace(" ", "_")
        dash_filename = f"{safe_title}.json"
        with open(os.path.join(export_dir, "dashboards", dash_filename), "w", encoding="utf-8") as f:
            json.dump(dash_data, f, indent=2)
        print(f"Exported Dashboard: {d['dashboard_title']}")

    # 5. Metadata manifest
    manifest = {
        "version": "1.0.0",
        "type": "dashboard_bundle",
        "created_at": datetime.utcnow().isoformat() + "Z",
        "generator": "Springer Capital Compliance Bundle Exporter",
        "dashboard_count": len(dashboards),
        "chart_count": len(slices),
        "dataset_count": len(tables),
        "database_count": len(dbs)
    }
    with open(os.path.join(export_dir, "metadata.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    # 6. Create ZIP bundle
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
        for root, _, files in os.walk(export_dir):
            for file in files:
                abs_file = os.path.join(root, file)
                rel_file = os.path.relpath(abs_file, export_dir)
                zipf.write(abs_file, os.path.join("dashboard_bundle", rel_file))
    
    print(f"\nBundle successfully archived to: {zip_path} ({os.path.getsize(zip_path)} bytes)")

if __name__ == "__main__":
    export_bundle()
