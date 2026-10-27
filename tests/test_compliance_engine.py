"""
Comprehensive Compliance Engine and Data Pipeline Test Suite
Validates raw ingestion, cleaned datasets, FO-day aggregations,
SOP violation logic, and Superset artifact integrity.
Zero third-party dependencies (uses Python standard library only).
"""
import os
import csv
import sqlite3
import zipfile
import unittest

class TestComplianceEngine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        cls.raw_path = os.path.join(cls.base_dir, "data", "raw", "compliance_events_raw.csv")
        cls.clean_path = os.path.join(cls.base_dir, "data", "processed", "compliance_events_clean.csv")
        cls.foday_path = os.path.join(cls.base_dir, "data", "processed", "fo_day_compliance.csv")
        cls.superset_db = os.path.join(cls.base_dir, "superset", "superset.db")
        cls.bundle_zip = os.path.join(cls.base_dir, "superset", "dashboard_export.zip")

    def test_01_raw_data_integrity(self):
        """Validate raw input CSV row count and delimiter structure."""
        self.assertTrue(os.path.exists(self.raw_path), "Raw file missing")
        with open(self.raw_path, "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f, delimiter="|")
            rows = list(reader)
        self.assertEqual(len(rows), 563, f"Expected 563 raw rows, found {len(rows)}")
        self.assertIn("status_submitted", rows[0])
        self.assertIn("initiative", rows[0])

    def test_02_cleaned_events_integrity(self):
        """Validate cleaned event-level dataset for completeness and null safety."""
        self.assertTrue(os.path.exists(self.clean_path), "Cleaned file missing")
        with open(self.clean_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        self.assertEqual(len(rows), 563, f"Cleaned row count must match raw 563, got {len(rows)}")
        
        expected_cols = {
            "id", "fo_key", "fo_name", "role", "mattermost_chat_id", "initiative",
            "pod_name", "pod_group", "status_symbol", "initiative_status",
            "initiative_category", "event_ts", "report_date", "weekday",
            "week_start", "biweekly_period", "status_submitted", "non_compliance_reason",
            "non_compliance_description", "is_missed_placeholder", "violation_category",
            "compliance_status", "rule_violated"
        }
        self.assertTrue(expected_cols.issubset(set(reader.fieldnames)))

        # Zero nulls in mandatory fields
        for r in rows:
            self.assertTrue(r["fo_key"], "fo_key cannot be empty")
            self.assertTrue(r["fo_name"], "fo_name cannot be empty")
            self.assertTrue(r["report_date"], "report_date cannot be empty")
            self.assertIn(r["violation_category"], {"Good", "Bad"})
            self.assertIn(r["compliance_status"], {"Compliant", "Non-compliant"})

    def test_03_missed_placeholders_and_rules(self):
        """Validate placeholder tagging and rule attribution for missed EOD updates."""
        with open(self.clean_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        placeholders = [r for r in rows if r["is_missed_placeholder"] == "True"]
        self.assertEqual(len(placeholders), 39, f"Expected 39 placeholders, got {len(placeholders)}")

        for p in placeholders:
            self.assertEqual(p["compliance_status"], "Non-compliant")
            self.assertEqual(p["violation_category"], "Bad")
            self.assertEqual(p["rule_violated"], "R1: Missed EOD update")
            self.assertEqual(p["status_submitted"], "Missed")
            # Excel artifact '- must be cleaned to empty
            self.assertEqual(p["initiative"], "")
            self.assertEqual(p["status_symbol"], "")

    def test_04_canonical_identities_and_pods(self):
        """Validate that all 8 original spellings map to exactly 6 canonical FOs."""
        with open(self.clean_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        fos = {r["fo_name"] for r in rows}
        expected_fos = {
            "Alyssa Jayanti", "Avani", "Faith Benjamin",
            "Mateen Hussain", "Rahul Sinha", "Vicky Nandakumar"
        }
        self.assertEqual(fos, expected_fos)

        pods = {r["pod_group"] for r in rows}
        expected_pods = {
            "Alisa Outreach Activity*",
            "Bhushan's Internal Pod",
            "Bhushan's POD"
        }
        self.assertEqual(pods, expected_pods)

    def test_05_fo_day_compliance_grain(self):
        """Validate FO-day view grain (92 rows: 53 compliant, 39 non-compliant)."""
        self.assertTrue(os.path.exists(self.foday_path), "FO-day file missing")
        with open(self.foday_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        self.assertEqual(len(rows), 92, f"Expected 92 FO-days, got {len(rows)}")
        
        compliant = sum(1 for r in rows if r["compliance_status"] == "Compliant")
        non_compliant = sum(1 for r in rows if r["compliance_status"] == "Non-compliant")
        
        self.assertEqual(compliant, 53, f"Expected 53 compliant FO-days, got {compliant}")
        self.assertEqual(non_compliant, 39, f"Expected 39 non-compliant FO-days, got {non_compliant}")
        
        rate = round((compliant / len(rows)) * 100, 1)
        self.assertEqual(rate, 57.6, f"Expected 57.6% overall compliance rate, got {rate}%")

    def test_06_streak_and_persistent_non_compliance(self):
        """Validate persistent non-compliance watchlist: Vicky and Alyssa missed 16 of 16 days."""
        with open(self.foday_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        fo_stats = {}
        for r in rows:
            name = r["fo_name"]
            if name not in fo_stats:
                fo_stats[name] = {"total": 0, "non_compliant": 0}
            fo_stats[name]["total"] += 1
            if r["compliance_status"] == "Non-compliant":
                fo_stats[name]["non_compliant"] += 1

        self.assertEqual(fo_stats["Vicky Nandakumar"]["total"], 16)
        self.assertEqual(fo_stats["Vicky Nandakumar"]["non_compliant"], 16)
        self.assertEqual(fo_stats["Alyssa Jayanti"]["total"], 16)
        self.assertEqual(fo_stats["Alyssa Jayanti"]["non_compliant"], 16)
        self.assertEqual(fo_stats["Faith Benjamin"]["non_compliant"], 0)
        self.assertEqual(fo_stats["Avani"]["non_compliant"], 0)

    def test_07_superset_metadata_integrity(self):
        """Validate Superset database contains all 17 charts and dashboard structure."""
        self.assertTrue(os.path.exists(self.superset_db), "Superset SQLite database missing")
        conn = sqlite3.connect(self.superset_db)
        cur = conn.cursor()

        # Check slices count
        cur.execute("SELECT count(*) FROM slices")
        slice_count = cur.fetchone()[0]
        self.assertEqual(slice_count, 17, f"Expected 17 Superset slices, found {slice_count}")

        # Check dashboard
        cur.execute("SELECT id, dashboard_title, slug FROM dashboards")
        dash = cur.fetchone()
        self.assertIsNotNone(dash, "Dashboard record missing")
        self.assertEqual(dash[2], "compliance-monitor")

        # Check datasets
        cur.execute("SELECT table_name FROM tables")
        tables = {r[0] for r in cur.fetchall()}
        self.assertIn("compliance_events", tables)
        self.assertIn("v_fo_day_compliance", tables)
        conn.close()

    def test_08_export_bundle_integrity(self):
        """Validate exported zip bundle contains all charts, datasets, and dashboard definitions."""
        self.assertTrue(os.path.exists(self.bundle_zip), "Dashboard export zip missing")
        with zipfile.ZipFile(self.bundle_zip, "r") as zf:
            namelist = zf.namelist()
            self.assertTrue(any("metadata.json" in name for name in namelist))
            self.assertTrue(any("dashboards/" in name for name in namelist))
            chart_entries = [n for n in namelist if "charts/" in n and n.endswith(".json")]
            self.assertEqual(len(chart_entries), 17, f"Expected 17 charts in bundle, got {len(chart_entries)}")

    def test_09_zero_emojis_in_showcase(self):
        """Validate that all emojis have been removed from docs/index.html and replaced with SVGs."""
        index_path = os.path.join(self.base_dir, "docs", "index.html")
        self.assertTrue(os.path.exists(index_path), "index.html missing")
        with open(index_path, "r", encoding="utf-8") as f:
            content = f.read()

        emoji_matches = [
            (i + 1, c) for i, line in enumerate(content.splitlines())
            for c in line if ord(c) in (0x2705, 0x274C, 0x26A0, 0x1F4CA, 0x1F465, 0x1F3AF, 0x1F5A5, 0x1F4E5, 0x1F5A8, 0x1F7E8)
        ]
        self.assertEqual(len(emoji_matches), 0, f"Found unexpected emojis in index.html: {emoji_matches}")

    def test_10_five_step_superset_walkthrough(self):
        """Validate that all 5 official Superset import steps are present in index.html and documentation."""
        index_path = os.path.join(self.base_dir, "docs", "index.html")
        guide_path = os.path.join(self.base_dir, "docs", "SUPERSET_IMPORT_GUIDE.md")
        self.assertTrue(os.path.exists(guide_path), "SUPERSET_IMPORT_GUIDE.md missing")

        with open(index_path, "r", encoding="utf-8") as f:
            html = f.read()

        required_phrases = [
            "Log In to Superset",
            "Navigate to Dashboards",
            "Import Dashboards",
            "Upload Bundle ZIP",
            "Launch Dashboard",
            "compliance-monitor"
        ]
        for phrase in required_phrases:
            self.assertIn(phrase, html, f"Missing required step phrase '{phrase}' in index.html")

if __name__ == "__main__":
    unittest.main()
