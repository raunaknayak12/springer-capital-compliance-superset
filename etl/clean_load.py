"""
ETL Pipeline for Pod Initiative SOP Compliance
Implements Q1-Q10 data cleaning rules, D1 (Option B) compliance logic,
and produces validated clean datasets for PostgreSQL & Superset.
"""

import os
import re
import pandas as pd
import numpy as np
from datetime import datetime

RAW_DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "raw", "compliance_events_raw.csv")
PROCESSED_DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "processed", "compliance_events_clean.csv")
FO_DAY_DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "processed", "fo_day_compliance.csv")

FO_NAME_MAP = {
    'mateen.hussain': ('mateen.hussain', 'Mateen Hussain'),
    'Mateen Hussain': ('mateen.hussain', 'Mateen Hussain'),
    'rahul.sinha': ('rahul.sinha', 'Rahul Sinha'),
    'Rahul Sinha': ('rahul.sinha', 'Rahul Sinha'),
    'avani': ('avani', 'Avani'),
    'faith.benjamin': ('faith.benjamin', 'Faith Benjamin'),
    'Vicky Nandakumar': ('vicky.nandakumar', 'Vicky Nandakumar'),
    'Alyssa Jayanti': ('alyssa.jayanti', 'Alyssa Jayanti'),
}

def clean_data():
    print(f"Loading raw data from: {RAW_DATA_PATH}")
    # Q1: Pipe-delimited, UTF-8 with BOM
    df = pd.read_csv(RAW_DATA_PATH, sep='|', encoding='utf-8-sig')
    print(f"Loaded raw records: {len(df)}")

    # Q2: Clean header names
    df = df.rename(columns={
        'status _symbol': 'status_symbol',
        'non_compliance _discription': 'non_compliance_description',
        'category_reason': 'non_compliance_reason',
        'category_initiative': 'initiative_category'
    })

    # Q3: FO Canonicalization (fo_key & fo_name)
    df['fo_key'] = df['fo_name'].map(lambda x: FO_NAME_MAP.get(str(x).strip(), (str(x).lower().replace(' ', '.'), str(x).title()))[0])
    df['fo_name'] = df['fo_name'].map(lambda x: FO_NAME_MAP.get(str(x).strip(), (str(x).lower().replace(' ', '.'), str(x).title()))[1])

    # Q10: Pod Grouping (D3 Decided: Keep separate)
    df['pod_group'] = df['pod_name'].astype(str)

    # Q4: Standardize initiative_status
    df['initiative_status'] = df['initiative_status'].astype(str).str.strip().replace({'Not done': 'Not Done'})

    # Q5: Placeholder flag for Missed EOD rows
    is_missed = (df['status_submitted'] == 'Missed') | (df['initiative'].astype(str).str.strip() == "'-")
    df['is_missed_placeholder'] = is_missed

    # Clean placeholder fields
    df.loc[is_missed, 'initiative'] = np.nan
    df.loc[is_missed, 'status_symbol'] = np.nan

    # Q6: Placeholder category cleanup
    df.loc[is_missed, 'initiative_category'] = np.nan

    # Non-placeholder string cleanup: remove leading Excel artifacts like "'- "
    def strip_excel_prefix(val):
        if pd.isna(val):
            return val
        s = str(val).strip()
        if s.startswith("'-"):
            s = s[2:].strip()
        return s

    df.loc[~is_missed, 'initiative'] = df.loc[~is_missed, 'initiative'].apply(strip_excel_prefix)

    # Q8: Uncategorized rows
    df.loc[(~is_missed) & (df['initiative_category'].isna() | (df['initiative_category'] == 'Bad')), 'initiative_category'] = 'Uncategorised'

    # Q9: Date & Period Parsing
    df['event_ts'] = pd.to_datetime(df['date'], format='%d/%m/%Y %H:%M')
    df['report_date'] = df['event_ts'].dt.strftime('%Y-%m-%d')
    df['weekday'] = df['event_ts'].dt.strftime('%A')
    df['week_start'] = (df['event_ts'] - pd.to_timedelta(df['event_ts'].dt.weekday, unit='D')).dt.strftime('%Y-%m-%d')

    def assign_biweekly(dt):
        d = dt.date()
        p1_start, p1_end = pd.to_datetime('2026-08-24').date(), pd.to_datetime('2026-09-06').date()
        p2_start, p2_end = pd.to_datetime('2026-09-07').date(), pd.to_datetime('2026-09-20').date()
        p3_start, p3_end = pd.to_datetime('2026-09-21').date(), pd.to_datetime('2026-10-04').date()
        if p1_start <= d <= p1_end:
            return 'P1: 24 Aug - 06 Sep 2026'
        elif p2_start <= d <= p2_end:
            return 'P2: 07 Sep - 20 Sep 2026'
        elif p3_start <= d <= p3_end:
            return 'P3: 21 Sep - 04 Oct 2026'
        return 'Other'

    df['biweekly_period'] = df['event_ts'].apply(assign_biweekly)

    # Q7 & D1 (Option B): Determine Compliance & Rule Violations
    # Compute day-level aggregates for rules R1, R2, R3
    day_stats = df.groupby(['fo_key', 'report_date']).agg(
        total_rows=('id', 'count'),
        real_initiatives=('is_missed_placeholder', lambda s: (~s).sum()),
        has_missed_placeholder=('is_missed_placeholder', 'any'),
        has_null_symbol_on_real=('status_symbol', lambda s: s.isna().any()) # on all rows in group
    ).reset_index()

    # R1: Missed EOD update
    # R2: < 2 real initiatives assigned/reported
    # R3: Real initiative missing status symbol
    day_stats['day_rule_violated'] = 'None'
    day_stats['day_violation'] = 'Good'

    for idx, row in day_stats.iterrows():
        if row['has_missed_placeholder']:
            day_stats.at[idx, 'day_violation'] = 'Bad'
            day_stats.at[idx, 'day_rule_violated'] = 'R1: Missed EOD update'
        elif row['real_initiatives'] < 2:
            day_stats.at[idx, 'day_violation'] = 'Bad'
            day_stats.at[idx, 'day_rule_violated'] = 'R2: < 2 initiatives reported'
        elif row['has_null_symbol_on_real']:
            day_stats.at[idx, 'day_violation'] = 'Bad'
            day_stats.at[idx, 'day_rule_violated'] = 'R3: Missing status symbol'

    # Merge FO-day violation status back to event level
    df = df.merge(
        day_stats[['fo_key', 'report_date', 'day_violation', 'day_rule_violated']],
        on=['fo_key', 'report_date'],
        how='left'
    )

    df['violation_category'] = df['day_violation']
    df['rule_violated'] = df['day_rule_violated']
    df['compliance_status'] = df['violation_category'].map({'Good': 'Compliant', 'Bad': 'Non-compliant'})
    df.drop(columns=['day_violation', 'day_rule_violated', 'date'], inplace=True)

    # Clean chat id formatting
    df['mattermost_chat_id'] = df['mattermost_chat_id'].replace({'nan': np.nan})
    df.loc[df['mattermost_chat_id'].isna(), 'mattermost_chat_id'] = None

    # Reorder columns logically
    cols = [
        'id', 'fo_key', 'fo_name', 'role', 'pod_name', 'pod_group',
        'mattermost_chat_id', 'event_ts', 'report_date', 'weekday', 'week_start', 'biweekly_period',
        'status_submitted', 'is_missed_placeholder',
        'initiative', 'status_symbol', 'initiative_status', 'initiative_category',
        'violation_category', 'compliance_status', 'rule_violated',
        'non_compliance_reason', 'non_compliance_description'
    ]
    df = df[cols]

    # Save cleaned event-level CSV
    os.makedirs(os.path.dirname(PROCESSED_DATA_PATH), exist_ok=True)
    df.to_csv(PROCESSED_DATA_PATH, index=False, encoding='utf-8')
    print(f"Saved clean event records ({len(df)} rows) to: {PROCESSED_DATA_PATH}")

    # Build FO-day aggregated dataset
    fo_days = df.groupby(['fo_key', 'fo_name', 'pod_group', 'report_date', 'weekday', 'week_start', 'biweekly_period']).agg(
        initiatives_reported=('is_missed_placeholder', lambda s: (~s).sum()),
        done=('initiative_status', lambda s: (s == 'Done').sum()),
        in_progress=('initiative_status', lambda s: (s == 'In Progress').sum()),
        not_done=('initiative_status', lambda s: ((s == 'Not Done') & (~df.loc[s.index, 'is_missed_placeholder'])).sum()),
        eod_missed=('is_missed_placeholder', 'any'),
        violation_category=('violation_category', 'first'),
        compliance_status=('compliance_status', 'first'),
        rule_violated=('rule_violated', 'first')
    ).reset_index()

    fo_days.to_csv(FO_DAY_DATA_PATH, index=False, encoding='utf-8')
    print(f"Saved FO-day records ({len(fo_days)} days) to: {FO_DAY_DATA_PATH}")

    return df, fo_days

if __name__ == "__main__":
    clean_data()
