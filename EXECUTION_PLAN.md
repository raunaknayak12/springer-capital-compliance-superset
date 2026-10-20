# Pod Initiative SOP — Compliance Dashboard in Apache Superset
### Execution Runbook (v0.2 — PLAN ONLY, nothing has been built yet; D1–D3 decided)

| | |
|---|---|
| **Client / source** | Springer Capital — *Pod Initiative SOP v2* (Biz Ops, effective June 2026) |
| **Dataset** | `a7e390b0-de1b-49d9-a08a-45aefb87312f 1.csv` (563 rows, 28 Aug – 28 Sep 2026) |
| **Audience** | Business Operations (Biz Ops) department |
| **Repo target** | `github.com/raunaknayak12/<repo-name>` (name proposed in §8) |
| **Prepared** | 21 Oct 2026 |

> **Working rule for this project:** every phase ends at a **🛑 GATE**. Nothing important (data rules, charts, dashboard layout, repo publishing) is built or committed until you reply *approved* or *changes: …* at that gate. Defaults are proposed, never silently applied.

---

## 1. Your requirements → how this plan covers them

| # | Requirement | Covered by |
|---|---|---|
| 1 | Dashboard useful for Biz Ops | §6 — four tabs organised around Biz Ops questions (who is compliant, where, why, what to escalate) |
| 2 | Appropriate filters | §6.3 — native filters (date, pod, FO, compliance status, initiative category/status, bi-weekly period) |
| 3 | `violation_category` = **Bad** if anything in the SOP is not done, else **Good** | §4 — rule-by-rule mapping of the SOP to testable checks; **Decision D1** |
| 4 | See **Compliance vs Non-compliance** in Superset | §6 — Tab 1 leads with this; `Good → Compliant`, `Bad → Non-compliant` |
| 5 | GitHub repo under `raunaknayak12`, a commit for every change | §8 — commit convention + planned commit log (28 commits) |
| 6 | Backup page showcasing the visualizations with filters | §7 — static, filterable showcase page + Superset screenshots |
| 7 | Ask before anything important/impactful | §9 — gates at the end of every phase; §10 — open decisions |

**Limits of what I can do from this chat (please read):** I can't log in to your GitHub or run a Superset server for you from here. I will prepare the whole repo locally (with the full commit history) and hand it to you as a zip plus the exact `git remote add` / `git push` commands. Superset itself runs on your machine via Docker; I'll give you the commands and the exported dashboard bundle to import.

---

## 2. What was in the zip

### 2.1 SOP summary (Pod Initiative SOP v2, Biz Ops)
The SOP makes Pod Managers (PMs) assign initiatives to Financial Outreach (FO) staff daily, and requires each FO to post an **EOD status update** with ✅ / ❌ / 🟨 after every initiative.

Compliance Standard (SOP §3.5) — execution is compliant only if:
1. A minimum of **two initiatives** are assigned by the PM.
2. Initiatives are **documented and visible** in the Outreach Activity Chat.
3. Initiatives are **clear, actionable, attributable** to a specific FO.
4. Each FO posts a **Status Update by EOD every day**, with ✅/❌ appended after every initiative.

Other SOP facts that matter for the dashboard:
- Standard initiative under *Operations* for every FO every day: **"All CRM/Cadence due tasks status to be updated"** (§3.4.1).
- Initiatives are grouped into **Operations / Outreach / New Initiative-Idea**.
- SLA: status update posted the **same day**, **no carry-over** (§5.3).
- **Bi-weekly Compliance Report** is shared with the Pod (§4.1) → the dashboard should be able to show bi-weekly periods.
- Exceptions (PM absence, outage, no FO activity) must be recorded (§5.4).
- Escalation to Biz Ops: **PM** misses the Daily Update 2+ consecutive business days (§4.3).

### 2.2 Dataset profile (verified against the file)
- Format: `|`-delimited (not comma), UTF-8 with BOM, CRLF line endings → opening it as a normal CSV breaks.
- **563 rows × 14 columns**, `id` unique (351–972). Date range **28 Aug 2026 → 28 Sep 2026**, 22 distinct dates, Mon–Fri only. All `role` = JFO.
- `status_submitted`: **524 Submitted**, **39 Missed**.
- `violation_category`: **524 Good**, **37 Bad**, **2 blank** (ids 464 and 465, both Missed on 02 Sep).
- `initiative_status`: ✅ Done 420 · 🟨 In Progress 48 · ❌ Not Done 56 · 39 placeholder rows.
- `category_initiative`: Operations 204 · Initiative 82 · Outreach 68 · blank 170 · "Bad" 39.
- **Grain:** one row = one initiative reported by one FO on one day. A *missed* EOD update is stored as **one placeholder row** (initiative `'-`, symbol `'-`, reason *"EOD status update not submitted."*).

**Preview of what the data already says** (raw, before any cleaning decisions):
- 92 FO-days in total (FO × date): **53 compliant, 39 non-compliant → 57.6 % compliance**.
- Two FOs (Vicky Nandakumar, Alyssa Jayanti — both in *Alisa Outreach Activity\**) missed EOD on **16 of 16** logged days (longest run: 9 consecutive logged business days).
- Rahul Sinha missed 5 of 19 days, Mateen Hussain 2 of 21; Faith Benjamin and Avani missed none.

---

## 3. Data quality issues and the cleaning rules proposed

| # | Issue found | Proposed rule |
|---|---|---|
| Q1 | File is pipe-delimited, BOM + CRLF | Read with `sep='|'`, `encoding='utf-8-sig'` |
| Q2 | Headers contain spaces/typo: `status _symbol`, `non_compliance _discription` | Rename → `status_symbol`, `non_compliance_description` |
| Q3 | Same person, different spellings (8 spellings → 6 people): `mateen.hussain` / `Mateen Hussain`, `rahul.sinha` / `Rahul Sinha`, `avani` | Create `fo_key` (lower, dotted) and `fo_name` display (Title Case) |
| Q4 | `initiative_status` has `Not done` (55) and `Not Done` (40, of which 39 are the missed-EOD placeholders) | Standardise to `Not Done` |
| Q5 | Missed placeholders carry `'-` (Excel apostrophe artifact) in `initiative` and `status_symbol` | Set to NULL; add `is_missed_placeholder = TRUE`; **exclude from initiative counts** (otherwise "Not Done" is overstated by 39) |
| Q6 | `category_initiative = 'Bad'` on the 39 placeholders (violation label leaked into the wrong column) | Set to NULL; violation lives only in `violation_category` |
| Q7 | 2 rows have blank `violation_category` (ids 464, 465) although Missed | Derive from rules in §4 → **Bad** |
| Q8 | 170 initiative rows have no `category_initiative` | Label `Uncategorised` (kept visible, not dropped) |
| Q9 | Dates are `dd/mm/yyyy HH:MM` text; 11 rows on 28 Aug are `00:00` and have no `mattermost_chat_id` | Parse to timestamp, add `report_date`, `weekday`, `week_start`, `biweekly_period`; keep blank chat ids as NULL |
| Q10 | Pod names: `Bhushan's POD` (170 rows) and `Bhushan's Internal Pod` (352 rows) look like the same pod; they have different chat ids and overlapping people | **Decided (D3): keep the pods separate.** `pod_group` = raw `pod_name`, no merging |

Raw file is committed **untouched** under `data/raw/`; all cleaning is done by a script so it is reproducible.

---

## 4. Compliance logic — what makes a record "Bad"

SOP rule → what the data can actually test:

| ID | SOP requirement | Testable with this data? | Result in current data |
|---|---|---|---|
| **R1** | FO posts EOD Status Update every day (§3.5-4, §5.5) | ✅ Yes — `status_submitted` | **39 FO-days violate** |
| **R2** | ≥ 2 initiatives per FO per day (§3.5-1) | ✅ Yes — count of real initiative rows per FO-day | 0 violations (min is 3 per submitted FO-day) |
| **R3** | Every initiative has ✅/❌/🟨 appended (§3.5-4) | ✅ Yes — `status_symbol` not null | 0 violations |
| **R4** | Standard initiative "All CRM/Cadence due tasks status to be updated" under Operations, every FO, every day (§3.4.1) | ⚠️ Partly — text match only | A rough text match finds it on only **~3 of 53** submitted FO-days. Wording varies ("Maintain CRM hygiene" etc.), so this **needs your review before it drives Good/Bad** |
| R5 | Initiatives documented/visible in chat (§3.5-2) | ⚠️ Weak proxy — `mattermost_chat_id` present | Only the 11 rows of 28 Aug are blank |
| R6 | Initiatives clear, actionable, attributable (§3.5-3) | ❌ Subjective; attribution is always present | Not computed |
| R7 | PM completes Audit; PM posts Daily Update; PM escalation on 2+ missed days (§4.3) | ❌ Dataset has **FO-side records only** | Not computed |
| R8 | Exceptions (PTO/outage) recorded (§5.4) | ❌ No exception field in dataset | Not computed — every Missed counts as Non-compliant |

### ✅ Decision D1 — DECIDED: **Option B**. (Options kept below for reference.)

| Option | Bad if… | Effect |
|---|---|---|
| **A — Literal** | R1 only (matches your existing column, plus fixes the 2 blanks) | 39 Bad FO-days → 57.6 % compliant |
| **B — Testable SOP rules** *(recommended)* | R1 **or** R2 **or** R3 | Same numbers today (R2/R3 have 0 violations) but the logic is complete and will catch them in future data; every Bad row stores *which rule* was broken |
| **C — Strict** | B **or** R4 | Almost every FO-day becomes Bad — a very different headline. Only choose this if R4 is truly mandatory every day |

Default if you don't choose: **B**, with R4 shown as a separate informational KPI ("Standard CRM initiative coverage") rather than a Good/Bad driver.

Two grains will be kept side by side:
- **Initiative-row grain** (563 → 524 real rows): `violation_category` per row — Good/Bad.
- **FO-day grain** (92 rows): the headline compliance unit. *An FO-day is Compliant only if no rule is broken that day.* Compliance % = compliant FO-days ÷ total FO-days.

Display labels: `Good → Compliant`, `Bad → Non-compliant` (original Good/Bad is kept in the data).

---

## 5. Data model (PostgreSQL, database `compliance`)

**Table `compliance_events`** — cleaned, row grain (columns): `id, fo_key, fo_name, role, mattermost_chat_id, initiative, pod_name, pod_group, status_symbol, initiative_status, initiative_category, event_ts, report_date, weekday, week_start, biweekly_period, status_submitted, non_compliance_reason, non_compliance_description, is_missed_placeholder, violation_category, compliance_status, rule_violated`.

**View `v_fo_day_compliance`** — FO-day grain (illustrative SQL, final version goes in `sql/03_views.sql`):

```sql
CREATE OR REPLACE VIEW v_fo_day_compliance AS
SELECT
  fo_key, fo_name, pod_group, report_date, week_start, biweekly_period,
  COUNT(*) FILTER (WHERE NOT is_missed_placeholder)                          AS initiatives_reported,
  COUNT(*) FILTER (WHERE initiative_status = 'Done')                         AS done,
  COUNT(*) FILTER (WHERE initiative_status = 'In Progress')                  AS in_progress,
  COUNT(*) FILTER (WHERE initiative_status = 'Not Done'
                   AND NOT is_missed_placeholder)                            AS not_done,
  BOOL_OR(is_missed_placeholder)                                             AS eod_missed,
  CASE WHEN BOOL_OR(is_missed_placeholder)                                           -- R1
         OR COUNT(*) FILTER (WHERE NOT is_missed_placeholder) < 2                    -- R2
         OR BOOL_OR(NOT is_missed_placeholder AND status_symbol IS NULL)             -- R3
       THEN 'Bad' ELSE 'Good' END                                            AS violation_category
FROM compliance_events
GROUP BY fo_key, fo_name, pod_group, report_date, week_start, biweekly_period;
```

A second view (`v_fo_miss_streak`, window functions) supplies "consecutive missed days" for the watchlist (D8).

---

## 6. Dashboard design (for Biz Ops)

Name: **"Pod Initiative SOP — Compliance Monitor"**. Four tabs. *Chart list is a proposal — nothing is built until Gate G3.*

### Tab 1 — Compliance Overview *(answers: "How compliant are we?")*
| Chart | Type | Dataset / metric |
|---|---|---|
| Overall compliance rate | Big Number | `v_fo_day_compliance` — compliant ÷ total FO-days |
| Compliant FO-days | Big Number | count where Good |
| Non-compliant FO-days | Big Number | count where Bad |
| **Compliance vs Non-compliance** | Donut | FO-days by `compliance_status` |
| Daily compliance trend | Mixed (stacked bars + % line) | by `report_date` |
| Bi-weekly compliance (SOP §4.1) | Bar | by `biweekly_period` |

### Tab 2 — Pods & FOs *(answers: "Who and where?")*
| Chart | Type |
|---|---|
| Compliant vs Non-compliant by FO | Stacked bar |
| Compliant vs Non-compliant by pod | Stacked bar |
| FO × date compliance map | Heatmap (green = Good, red = Bad) |
| FO scorecard (days, compliant, non-compliant, %, last miss) | Table |

### Tab 3 — Non-compliance Detail *(answers: "What exactly went wrong, what do we act on?")*
| Chart | Type |
|---|---|
| Non-compliance log (date, FO, pod, rule, description) | Table with search |
| Violations by SOP rule | Bar |
| Watchlist: FOs with ≥ 2 consecutive missed days *(proposed operational flag, **not** an SOP rule — D8)* | Table |

### Tab 4 — Initiative Execution *(answers: "Is assigned work getting done?")*
| Chart | Type |
|---|---|
| Initiative status (Done / In Progress / Not Done) by category | Stacked bar |
| Completion rate by FO | Bar |
| Completion rate trend | Line |
| Standard CRM/Cadence initiative coverage (informational, R4) | Big Number |

> Initiative-level charts use real initiatives only (the 39 placeholders are excluded, see Q5).

### 6.3 Filters (Superset native filters, shown on every tab)
Date range (`report_date`) · Pod (`pod_group`) · FO (`fo_name`) · Compliance status (Compliant / Non-compliant) · Bi-weekly period · Initiative category · Initiative status. Cross-filtering on. Both datasets share column names (`fo_name`, `pod_group`, `report_date`, `compliance_status`) so one filter drives all charts; initiative-only filters are scoped to Tab 4 charts.

---

## 7. Backup showcase page (requirement 6)

A **static, single-page site** in `docs/` (publishable on GitHub Pages) that works even if Superset is not running:
- Same KPIs and charts as the dashboard, drawn client-side from the cleaned data (Chart.js, version-pinned CDN).
- **Working filters** that mirror the Superset ones (date range, pod, FO, compliance status, category, status).
- A gallery of **real screenshots exported from your Superset dashboard**, so the Superset result is also shown as-is.

Honest note: this page is a *replica* built from the same dataset, not a live Superset embed. A live embed (Superset embedded SDK) needs Superset running and reachable, so it is not a true backup — available later on request (**D7**).

---

## 8. Repository

**Proposed name:** `springer-capital-compliance-superset`
**Visibility:** **private** (D2 decided). Because the repo is private, the showcase page is viewed locally or shared as a file unless you later choose to publish it (private-repo GitHub Pages needs a paid plan).

```
├── README.md
├── COMMIT_LOG.md                # generated from git log
├── docs/                        # showcase page + screenshots + plan
├── data/raw/                    # original files, never edited
├── data/processed/              # cleaned CSV
├── etl/clean_load.py            # cleaning + violation logic
├── sql/                         # schema, load, views
├── superset/                    # docker config, exported dashboard bundle
└── scripts/gen_commit_log.sh
```

**Commit convention:** Conventional Commits (`feat:`, `fix:`, `data:`, `docs:`, `chore:`, `test:`), **one logical change per commit**, files added explicitly (never `git add .`). `COMMIT_LOG.md` is generated from `git log` at the end of each phase, so every change is traceable.

### Planned commit log
| # | Phase | Commit message |
|---|---|---|
| C01 | 0 | `chore: initialise repository with .gitignore and README skeleton` |
| C02 | 0 | `docs: add Pod Initiative SOP v2 as source of truth` |
| C03 | 0 | `data: add raw compliance dataset (unmodified)` |
| C04 | 0 | `docs: add execution plan` |
| C05 | 1 | `docs: add data profile and issue log` |
| C06 | 1 | `feat(etl): normalise headers, names, statuses and dates` |
| C07 | 1 | `feat(etl): derive violation_category and rule_violated from SOP rules` |
| C08 | 1 | `test(etl): add validation checks (row counts, no null violation_category)` |
| C09 | 1 | `data: add cleaned dataset` |
| C10 | 2 | `chore(superset): add docker setup and requirements-local` |
| C11 | 2 | `feat(sql): add compliance schema and load script` |
| C12 | 2 | `feat(sql): add v_fo_day_compliance view` |
| C13 | 2 | `docs: add Superset setup notes` |
| C14 | 3 | `feat(superset): add datasets` |
| C15 | 3 | `feat(superset): add Compliance Overview charts` |
| C16 | 3 | `feat(superset): add Pods & FOs charts` |
| C17 | 3 | `feat(superset): add Non-compliance Detail charts` |
| C18 | 3 | `feat(superset): add Initiative Execution charts` |
| C19 | 4 | `feat(superset): assemble dashboard tabs and layout` |
| C20 | 4 | `feat(superset): add native filters` |
| C21 | 4 | `chore(superset): export dashboard bundle` |
| C22 | 5 | `feat(showcase): add static page scaffold` |
| C23 | 5 | `feat(showcase): add KPIs and charts` |
| C24 | 5 | `feat(showcase): add working filters` |
| C25 | 5 | `docs(showcase): add Superset screenshots` |
| C26 | 5 | `ci: add GitHub Pages deploy (only if approved)` |
| C27 | 6 | `docs: refresh commit log` |
| C28 | 6 | `docs: finalise README` |

This is the plan; if a step changes after your review, the commit list changes with it and the real hashes go into `COMMIT_LOG.md`.

---

## 9. Execution steps and gates

### Phase 0 — Repository setup
1. Create the repo (you run this, once, after approving the name/visibility):
   ```bash
   gh auth login
   gh repo create raunaknayak12/springer-capital-compliance-superset --private --clone
   ```
2. Add SOP, raw data, this plan → commits C01–C04.

🛑 **GATE G0** — approve the repo name and that the SOP/data may be stored there (visibility already decided: private).

### Phase 1 — Data cleaning and violation logic
1. Write the profile/issue log (C05) and `etl/clean_load.py` (C06–C07) implementing §3 and §4.
2. Validate: 563 rows in → 563 rows out; 0 null `violation_category`; 39 placeholders flagged; 92 FO-days (C08).
3. Output the cleaned CSV (C09) and show you a summary table of results.

🛑 **GATE G1** — you approve the cleaning results and the remaining defaults (D4–D9, mainly D5 and D6) before anything is loaded into Superset. D1–D3 are already decided.

### Phase 2 — Superset + database
1. Run Superset locally with Docker (pin a stable release; check the Superset docs for the current compose command for that version):
   ```bash
   git clone --depth 1 --branch <STABLE_TAG> https://github.com/apache/superset.git superset-src
   cd superset-src
   echo "psycopg2-binary" >> docker/requirements-local.txt   # skip if already bundled
   # set SUPERSET_SECRET_KEY in docker/.env-local if the version requires it; change the default admin password
   docker compose -f docker-compose-non-dev.yml up -d       # UI: http://localhost:8088
   ```
2. Create the `compliance` database inside the bundled Postgres and load the schema, data and views (C10–C13):
   ```bash
   docker exec -it superset_db psql -U superset -c "CREATE DATABASE compliance;"
   docker exec -i superset_db psql -U superset -d compliance < sql/01_schema.sql
   docker cp data/processed/compliance_events_clean.csv superset_db:/tmp/
   docker exec -i superset_db psql -U superset -d compliance < sql/02_load.sql
   docker exec -i superset_db psql -U superset -d compliance < sql/03_views.sql
   ```
   (container name, user and password come from `docker/.env` — verify before running.)
3. In Superset: *Settings → Database Connections → + Database → PostgreSQL*, URI `postgresql+psycopg2://superset:<password>@db:5432/compliance`.
4. Register `compliance_events` and `v_fo_day_compliance` as datasets; define metrics (compliance %, completion %) once on the datasets (C14).

🛑 **GATE G2** — you confirm Superset opens and the datasets show the expected counts (563 rows / 92 FO-days).

### Phase 3 — Charts (one tab at a time)
Build and show each tab's charts (C15–C18) **only after you approve that tab's chart list** from §6.

🛑 **GATE G3 (per tab)** — approve / change the chart list *before* it is built, then review the result.

### Phase 4 — Dashboard assembly and filters
1. Assemble the four tabs and layout (C19), add native filters and cross-filtering (C20).
2. Export the dashboard bundle: UI *Dashboards → ⋯ → Export*, or `superset export-dashboards -f dashboard.zip` (C21). Anyone can re-import it with *Import dashboards*.

🛑 **GATE G4** — you review the live dashboard and filters.

### Phase 5 — Backup showcase page
1. Build the static page (C22–C24), take screenshots from Superset ("Download as image") (C25), optional GitHub Pages deploy (C26).
2. If the page will be public: anonymise FO names first (D2).

🛑 **GATE G5** — you review the page locally before anything is published.

### Phase 6 — Wrap-up
README, `COMMIT_LOG.md` refresh (C27–C28), final zip with full git history plus push commands:
```bash
git remote add origin https://github.com/raunaknayak12/springer-capital-compliance-superset.git
git push -u origin main
```
🛑 **GATE G6** — final sign-off.

---

## 10. Decisions I need from you

| ID | Decision | My default if you don't say otherwise |
|---|---|---|
| **D1** ✅ | Violation logic | **Decided: B** (R1 or R2 or R3); R4 informational only |
| **D2** ✅ | Repo visibility | **Decided: Private**; anonymise FO names only if the showcase page is ever made public |
| **D3** ✅ | Merge the two Bhushan pods? | **Decided: keep separate** (three pods in filters) |
| D4 | FO display names | Title Case from the normalised key (`mateen.hussain` → *Mateen Hussain*, `avani` → *Avani*) |
| D5 | EOD cutoff time (SOP says "by EOD", no hour). Most posts are 18:00–19:59; 9 rows are at 21:xx | **No lateness rule**; only submitted vs missed |
| D6 | Bi-weekly buckets | Monday-anchored from 24 Aug 2026: P1 24 Aug–6 Sep, P2 7–20 Sep, P3 21 Sep–4 Oct |
| D7 | Showcase approach: static replica (recommended) vs live Superset embed | Static replica + screenshots |
| D8 | Include the "≥ 2 consecutive missed days" watchlist? (Operational flag; the SOP's own escalation rule is about PMs, not FOs) | Include, labelled "not an SOP rule" |
| D9 | Do you have a list of approved exceptions (PTO/outage) for the Missed days? | None — every Missed counts as Non-compliant |

---

## 11. Known limitations (so the report isn't over-read)
- The dataset contains **FO-side EOD updates only**. PM-side obligations (Audit, ≥ 2 initiatives assigned, Daily Update, escalation) can't be verified; "≥ 2 initiatives" is tested on what each FO *reported*.
- No exception records → some "Missed" days may be legitimate exceptions under SOP §5.4.
- R4 (standard CRM/Cadence initiative) is text-matched and wording-sensitive.
- One month of data (28 Aug – 28 Sep 2026); bi-weekly trends have only 2–3 points.
- The two FOs with 16/16 missed days are all placeholder rows — worth confirming with Biz Ops whether they actually used the Outreach Activity Chat or were out of scope, before the dashboard is used to judge individuals.
