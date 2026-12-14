# Storytelling Slideshow Workflow — Hotel Bookings Data Wrangling (Task A–E)

**Design Rule:** **1–2 ideas per slide.** Keep text to short headlines + 2–3 crisp bullets or 1 visual/metric card. Move detailed code or full tables to speaker notes.

---

## Narrative Arc Overview

1. **Act I — Setup & Questions (Task A):** What data do we have, and what business questions matter?
2. **Act II — The Audit (Task B):** What is actually broken vs. what only *looks* unusual?
3. **Act III — Decisions & Trade-offs (Task C):** How we cleaned, transformed, integrated, and tested sensitivity—and *why*.
4. **Act IV — Proof & Honesty (Task D):** Automated validation (`11/12 PASS`), quality lift, and one real pipeline-order catch.
5. **Act V — Answers & Caveats (Task E):** Business insights for Q1–Q3 and the biases to keep in mind.

---

## Slide-by-Slide Structure (19 Slides)

### Act I: Setup & Task A — Data Understanding

#### Slide 1: Title & Hook
- **Idea:** Project identity + core tension (raw bookings look noisy, so raw metrics mislead).
- **On-Slide Content:**
  - Title: *From Raw Bookings to Reliable Decisions*
  - Subtitle: *Hotel Bookings Data Wrangling Pipeline (Task A–E)*
  - Authors: Iqbal Muhammad Rasyad (`5052251023`) & Muhamad Zulfikar Ali B.A.S (`5052251008`)
- **Visual:** Clean dark/minimal title layout.

#### Slide 2: The Dataset & Structure (Task A)
- **Idea:** `hotels.csv` is the union of Resort (`H1`) and City (`H2`) bookings—with no `booking_id`.
- **On-Slide Content:**
  - `119,390` rows × `32` columns (`40,060` Resort `H1` + `79,330` City `H2`)
  - Key structural gap: **no unique `booking_id`** (drives duplicate ambiguity later)
- **Visual:** Simple 2-block merge diagram (`H1` + `H2` → `hotels.csv`).

#### Slide 3: Our 3 Analytical Questions (Task A)
- **Idea:** Every wrangling decision serves 3 concrete hospitality questions.
- **On-Slide Content:**
  - **Q1 (Risk):** How do cancellation rate & `lead_time` differ by hotel, `market_segment`, and `deposit_type`?
  - **Q2 (Seasonality):** How do monthly/quarterly volume, `total_nights`, and realized revenue vary?
  - **Q3 (Customers):** Which `country` and `customer_type` drive bookings, revenue, and cancellations?
- **Visual:** 3 numbered pill cards.

---

### Act II: Task B — Quality Assessment

#### Slide 4: Baseline Quality Scorecard (Task B)
- **Idea:** Raw data has strong validity (`99.31%`), but weak uniqueness (`73.20%`) and type conformity (`50.00%`).
- **On-Slide Content:**
  - Completeness: `96.61%` | Uniqueness: `73.20%`
  - Validity: `99.31%` | Consistency: `97.95%` | Type Conformity: `50.00%` (`16/32`)
- **Visual:** `figures/task_b_findings_and_proof.png` (or 5 minimal KPI gauges).

#### Slide 5: Missing Data — MAR vs. MCAR (Task B)
- **Idea:** `company` (`94.31%`) and `agent` (`13.69%`) are structurally coupled (**MAR**); `country` (`0.41%`) and `children` (`0.003%`) are **MCAR**.
- **On-Slide Content:**
  - **MAR:** Booking via `company` leaves `agent` empty, and vice versa (negative correlation).
  - **MCAR:** `country` (`488` rows) and `children` (`4` rows) show no systemic bias.
- **Visual:** Small 2×2 table (`Column | Missing | Type`).

#### Slide 6: Duplicates — System Noise vs. Group Bookings (Task B)
- **Idea:** `31,994` exact duplicates (`26.80%`) cluster in `Transient-Party` (`53.32%`) and `Contract` (`22.99%`).
- **On-Slide Content:**
  - Exact duplicates: `31,994` rows (`26.80%`)
  - Potential duplicates: `4,887` rows (same guest profile, differing outcome/changes)
- **Speaker Note:** Without `booking_id`, multi-room group bookings look identical to duplicate rows.

#### Slide 7: Invalid Values & Category Drift (Task B)
- **Idea:** Small counts of impossible values plus ISO/category inconsistencies.
- **On-Slide Content:**
  - **Invalid:** `adr = -6.38` (`1`), zero guests (`180`), zero nights (`715`), `adults = 0` with kids (`223`)
  - **Inconsistent:** `meal = 'Undefined'` (`1,169`), `country = 'CN'` (`1,279`), `market_segment`/`distribution_channel = 'Undefined'` (`2` / `5`)
- **Visual:** Clean 2-column split (*Impossible Values* vs. *Category Drift*).

#### Slide 8: Outliers — Error vs. Valid Reality (Task B)
- **Idea:** Extreme `adr` (`5400.0`) and guest counts (`adults = 55`) are errors; long `stays` (`50`) and `lead_time` (`737`) are real.
- **On-Slide Content:**
  - **Likely Errors:** `adr = 5400.0` (1-night stay, no requests), `adults = 55`, `children = 10`, `babies = 10`
  - **Valid Extremes:** `stays_in_week_nights = 50`, `lead_time = 737`, `days_in_waiting_list = 391` (always `<= lead_time`)
- **Visual:** Side-by-side comparison (*Flag as Error* vs. *Keep as Valid*).

---

### Act III: Task C — Cleaning, Transformation & Sensitivity

#### Slide 9: Pipeline Architecture (Task C)
- **Idea:** Modular, reproducible pipeline (`src/cleaning.py` → `src/transformation.py`).
- **On-Slide Content:**
  - C1 Missing → C2 Duplicates/Invalid/Categories/Types/Outliers → C3 Features → C4 Integration → C5 Sensitivity
- **Visual:** `figures/pipeline_function_architecture.png`.

#### Slide 10: C1 Decisions — Missing Data & Justifications
- **Idea:** Match imputation complexity to the missingness mechanism.
- **On-Slide Content:**
  - `company` → `0`; `agent` → `0` if `company != 0`, else mode (reflects channel substitution)
  - `country` → **mode per `market_segment`** (faster than kNN, avoids collapsing into one country)
  - `children` → **drop 4 rows** (identical result to kNN, avoids unfounded assumptions)

#### Slide 11: C2 Decisions — Duplicates & Invalid Rows
- **Idea:** Remove exact duplicates and impossible rows; preserve ambiguous operational edge cases.
- **On-Slide Content:**
  - **Exact duplicates:** Dropped (`keep='first'`)
  - **Potential duplicates:** Keep `is_canceled == 0` first, then max `booking_changes` (treats updates as latest state)
  - **Invalid rows:** Drop `adr < 0`, `total_guests == 0`, `total_nights == 0`; **keep** `adults == 0` with kids (`223` rows)

#### Slide 12: C2 Decisions — Categories, Types & Domain Outliers
- **Idea:** Domain rules beat blind statistical rules (IQR failed on discrete columns).
- **On-Slide Content:**
  - `'Undefined'` `meal` → `'SC'`; `'CN'` → `'CHN'`; `children` → `Int64`, `agent`/`company` → `object`
  - **Outliers:** Flagged `potential_error` via domain thresholds (`adr > 5000`, `adults > 10`, `children > 5`, `babies > 5`) instead of IQR (`IQR = 0` flagged normal `1`-guest bookings)
- **Visual:** `figures/task_c_decisions_and_impact.png`.

#### Slide 13: C3 & C4 — Feature Construction & Integration
- **Idea:** Engineered 8 analytical features and verified `H1 + H2` structural equivalence.
- **On-Slide Content:**
  - **8 New Features:** `total_guests`, `total_nights`, `total_stay_days`, `estimated_revenue`, `arrival_month_number`, `arrival_date`, `arrival_quarter`, `arrival_day_name`
  - **Integration (`C4`):** `H1 (40,060)` + `H2 (79,330)` = `119,390` rows × `32` cols, matching `hotels.csv`

#### Slide 14: C5 Sensitivity Analysis — Does Our Choice Change the Story?
- **Idea:** Main vs. Alternative pipeline differ by only `0.18%` in cancellation rate—the real shift came from removing exact duplicates.
- **On-Slide Content:**
  - **Scenario A (Main — Mode/Drop + Resolve Potential):** `79,898` rows | Cancel Rate `27.51%` | Mean ADR `108.85`
  - **Scenario B (Alt — kNN + Flag Potential):** `86,618` rows | Cancel Rate `27.69%` | Mean ADR `107.25`
  - **Raw Data (Before Exact Dedup):** Cancel Rate `~37.26%`
- **Visual:** Clean 3-row comparison card (`Raw` vs. `Scenario A` vs. `Scenario B`).

---

### Act IV: Task D — Validation & Quality Lift

#### Slide 15: Automated Validation (`12/12 PASS`)
- **Idea:** Automated checks proved schema/domain integrity and caught a pipeline-order edge case (`VAL-08`) that was immediately resolved.
- **On-Slide Content:**
  - **12 `PASS`, `0 FAIL`:** Schema (`42` cols), zero nulls, domain/business rules, `H1+H2` integration, and `0` exact/subset duplicates
  - **Fix Applied:** Moved `handle_inconsistent_categories` (`'CN' → 'CHN'`) before `handle_duplicates`
- **Speaker Note:** Automated validation caught the 1-row subset duplicate caused by category standardization order, and reordering fixed it cleanly to `12/12 PASS`.

#### Slide 16: Quality Lift — Before vs. After (Task D)
- **Idea:** Every quality dimension reached `100.0%` with `12/12` validation checks passing.
- **On-Slide Content:**
  - Completeness: `96.61%` → **`100.0%`** (`+3.39%`)
  - Uniqueness: `73.20%` → **`100.0%`** (`+26.80%`)
  - Validity: `99.31%` → **`100.0%`** (`+0.69%`)
  - Consistency: `97.95%` → **`100.0%`** (`+2.05%`)
  - Type Conformity: `50.00%` → **`100.0%`** (`+50.00%`)
- **Visual:** Minimal 5-bar Before/After slope chart.

---

### Act V: Task E — Analytical Answers & Limitations

#### Slide 17: Q1 & Q2 — Cancellation Risk & Seasonality
- **Idea:** `Online TA` & long `lead_time` drive cancellations; Q3 (Jul–Aug) drives realized revenue.
- **On-Slide Content:**
  - **Q1:** `Online TA` leads both volume and cancellations; canceled bookings have much longer `lead_time`.
  - **Q2:** Volume & realized revenue (`is_canceled == 0`) peak in **Q3 (Jul–Aug)**; `Resort Hotel` has longer stays.
- **Visual:** `figures/eda_1_cancel_rate_by_segment.png` + `figures/eda_3_monthly_seasonality_revenue.png` (or split into 2 slides if presenting live with large charts).

#### Slide 18: Q3 — Top Markets & Customer Segments
- **Idea:** Portugal (`PRT`) and Western Europe (`GBR`, `FRA`, `ESP`, `DEU`) + `Transient` guests dominate bookings and revenue.
- **On-Slide Content:**
  - Top markets: `PRT`, `GBR`, `FRA`, `ESP`, `DEU` (with `'CN' → 'CHN'` consolidated)
  - Top segment: `Transient` leads total bookings and realized revenue
- **Visual:** `figures/eda_4_top_countries.png`.

#### Slide 19: Limitations & Analytical Bias (Task E)
- **Idea:** Transparent caveats so stakeholders don't misread the clean metrics.
- **On-Slide Content:**
  - **No `booking_id`:** Exact dedup may drop some legitimate multi-room bookings; prioritizing `is_canceled == 0` slightly lowers cancel rate.
  - **Mode Imputation:** `country` mode by `market_segment` slightly amplifies `PRT`.
  - **Revenue Filter:** `estimated_revenue` must always be filtered to `is_canceled == 0`.
