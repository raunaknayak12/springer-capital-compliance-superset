"""
Validation test suite for ETL pipeline.
Ensures compliance with all data quality rules (Q1-Q10) and SOP logic (D1 Option B).
"""

import os
import unittest
import pandas as pd

class TestComplianceETL(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.events_path = os.path.join(os.path.dirname(__file__), "..", "data", "processed", "compliance_events_clean.csv")
        cls.fo_days_path = os.path.join(os.path.dirname(__file__), "..", "data", "processed", "fo_day_compliance.csv")
        cls.df_events = pd.read_csv(cls.events_path)
        cls.df_fo_days = pd.read_csv(cls.fo_days_path)

    def test_row_count(self):
        """Input 563 rows must equal output 563 rows exactly."""
        self.assertEqual(len(self.df_events), 563)

    def test_no_null_violation_category(self):
        """Zero null values allowed in violation_category or compliance_status."""
        self.assertEqual(self.df_events['violation_category'].isna().sum(), 0)
        self.assertEqual(self.df_events['compliance_status'].isna().sum(), 0)
        self.assertEqual(set(self.df_events['violation_category'].unique()), {'Good', 'Bad'})
        self.assertEqual(set(self.df_events['compliance_status'].unique()), {'Compliant', 'Non-compliant'})

    def test_missed_placeholder_counts(self):
        """Exactly 39 placeholder rows must be identified."""
        placeholders = self.df_events[self.df_events['is_missed_placeholder'] == True]
        self.assertEqual(len(placeholders), 39)
        # All placeholders must have NULL initiative and status_symbol
        self.assertEqual(placeholders['initiative'].isna().sum(), 39)
        self.assertEqual(placeholders['status_symbol'].isna().sum(), 39)
        # All placeholders must be Non-compliant
        self.assertTrue((placeholders['compliance_status'] == 'Non-compliant').all())

    def test_fo_day_grain(self):
        """Exactly 92 FO-days: 53 compliant, 39 non-compliant."""
        self.assertEqual(len(self.df_fo_days), 92)
        status_counts = self.df_fo_days['compliance_status'].value_counts().to_dict()
        self.assertEqual(status_counts.get('Compliant', 0), 53)
        self.assertEqual(status_counts.get('Non-compliant', 0), 39)

    def test_fo_canonicalization(self):
        """Ensure 6 canonical FO names and keys."""
        expected_fos = {'Alyssa Jayanti', 'Avani', 'Faith Benjamin', 'Mateen Hussain', 'Rahul Sinha', 'Vicky Nandakumar'}
        self.assertEqual(set(self.df_events['fo_name'].unique()), expected_fos)
        self.assertEqual(set(self.df_fo_days['fo_name'].unique()), expected_fos)

    def test_biweekly_buckets(self):
        """Ensure only P1, P2, P3 buckets exist."""
        expected_buckets = {
            'P1: 24 Aug - 06 Sep 2026',
            'P2: 07 Sep - 20 Sep 2026',
            'P3: 21 Sep - 04 Oct 2026'
        }
        self.assertTrue(set(self.df_events['biweekly_period'].unique()).issubset(expected_buckets))

    def test_initiative_status_values(self):
        """Standardized initiative statuses."""
        valid_statuses = {'Done', 'In Progress', 'Not Done'}
        self.assertTrue(set(self.df_events['initiative_status'].unique()).issubset(valid_statuses))

if __name__ == '__main__':
    unittest.main()
