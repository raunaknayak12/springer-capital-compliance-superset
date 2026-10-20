# Data Profile and Issue Log: Pod Initiative Compliance Dataset

## Overview
- **Raw File**: `data/raw/compliance_events_raw.csv` (SHA / source file: `a7e390b0-de1b-49d9-a08a-45aefb87312f 1.csv`)
- **Row Count**: 563 rows × 14 columns
- **Date Range**: 28 Aug 2026 – 28 Sep 2026 (22 business days, Mon–Fri only)
- **Role**: All rows correspond to `role = 'JFO'` (Junior Financial Outreach)

## Identified Data Quality Issues (Q1 – Q10)

| ID | Issue Found | Raw Observation | Cleaning Resolution |
|---|---|---|---|
| **Q1** | Non-standard delimiter & encoding | Pipe-delimited (`\|`), UTF-8 BOM, CRLF line endings | Ingest via `pd.read_csv(sep='\|', encoding='utf-8-sig')` |
| **Q2** | Whitespace and typo in headers | `status _symbol`, `non_compliance _discription` | Rename to `status_symbol`, `non_compliance_description`, `category_reason` -> `non_compliance_reason` |
| **Q3** | Inconsistent FO casing & naming | 8 representations across 6 individuals (`mateen.hussain` / `Mateen Hussain`, `rahul.sinha` / `Rahul Sinha`, `avani`, etc.) | Normalize to canonical `fo_key` (e.g. `mateen.hussain`) and presentation `fo_name` (e.g. `Mateen Hussain`) |
| **Q4** | Case inconsistency in initiative status | 55 rows `Not done`, 40 rows `Not Done` (39 of which are missed EOD placeholders) | Standardize to canonical `Not Done` (along with `Done`, `In Progress`) |
| **Q5** | Excel apostrophe artifact in missed records | Missed EOD rows carry `'-` in `initiative` and `status_symbol` | Set to `NULL`; set boolean `is_missed_placeholder = True`; exclude placeholders from initiative execution KPIs |
| **Q6** | Violation label leaked into category | 39 placeholder rows have `category_initiative = 'Bad'` | Set `initiative_category` to `NULL` for placeholders; reserve violation tracking for `violation_category` |
| **Q7** | Missing violation values on missed submissions | IDs 464 and 465 (02 Sep 2026) have `status_submitted = 'Missed'` but blank `violation_category` | Derive deterministically: `violation_category = 'Bad'` per Rule R1 |
| **Q8** | Uncategorized initiative rows | 170 submitted initiatives lack `category_initiative` | Default to `'Uncategorised'` to ensure full visibility without data omission |
| **Q9** | Non-standard string timestamps | `dd/mm/yyyy HH:MM`; 11 rows on 28 Aug have `00:00` and NULL chat IDs | Parse to ISO timestamp; extract `report_date`, `weekday`, `week_start`, and `biweekly_period` |
| **Q10** | Pod granularity | `Bhushan's Internal Pod` (352 rows) vs `Bhushan's POD` (170 rows) | Maintained as distinct entities (`pod_group = pod_name`) per Biz Ops Decision D3 |

## Summary Metrics
- **Total FO-Days**: 92 FO-days (across 6 distinct FOs)
- **Submitted FO-Days**: 53
- **Missed FO-Days**: 39
- **Compliance Rate (FO-day)**: 57.6% (53 compliant / 92 total)
- **Top Non-Compliant Pod**: `Alisa Outreach Activity*` (100% missed rate, 16 of 16 days missed for Vicky Nandakumar and Alyssa Jayanti)
