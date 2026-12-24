# Delivery Performance, Delay Risk, and Logistics Efficiency Analysis in Global Supply Chain Operations

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://apl-logistics-delivery-performance-analysis-4ddfrk88uud2fclbp8.streamlit.app/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Research%20Paper-blue)](https://skm-edu4.github.io/apl-logistics-delivery-performance-analysis/research_paper.html)

**Case organisation:** APL Logistics (KWE Group)  
**Dataset:** `APL_Logistics.csv` — 180,519 order records × 40 source fields (164 countries, 23 order regions, 5 markets, 4 shipping modes)  
**Stack:** Python (pandas · NumPy · SciPy · matplotlib · seaborn · Plotly) · Streamlit · python-docx

This repository contains the complete internship project: a validated data pipeline, a full exploratory and diagnostic analysis, a live Streamlit dashboard, a research paper and an executive summary.

---

## 📦 Deliverables checklist

| # | Required deliverable | Status | Location |
|---|---|---|---|
| 1 | Data cleaning & validation | ✅ | `src/clean.py` → `data/apl_logistics_clean.csv`, `data/cleaning_report.json` |
| 2 | Delivery gap calculation & classification | ✅ | `Delivery Delay Gap`, `Delivery Class` columns (Early / On-time / Delayed) |
| 3 | Overall delivery performance analysis | ✅ | `src/analyze.py` §1 → `outputs/tables/kpi_summary.csv` |
| 4 | Shipping mode efficiency analysis | ✅ | `outputs/tables/shipping_mode_efficiency.csv`, `mode_delay_concentration.csv` |
| 5 | Regional & market diagnostics | ✅ | `outputs/tables/regional_delay_index.csv`, `market_efficiency.csv`, `country_delay_index.csv` |
| 6 | Customer segment impact analysis | ✅ | `outputs/tables/customer_segment_impact.csv` |
| 7 | Five project KPIs | ✅ | `outputs/tables/kpi_summary.csv` + `outputs/kpis.json` |
| 8 | Streamlit dashboard — 6 modules + 6 filters | ✅ | `app/app.py` · **live:** https://apl-logistics-delivery-performance-analysis-4ddfrk88uud2fclbp8.streamlit.app/ |
| 9 | Research paper (EDA, insights, recommendations) | ✅ | `reports/research_paper.md` **+ `.docx`** (15 figures, 17 tables) |
| 10 | Executive summary for government stakeholders | ✅ | `reports/executive_summary.md` **+ `.docx`** |
| 11 | Reproducible pipeline & tests | ✅ | `src/`, `tests/test_app.py` |

---

## 🔗 Submission links

| Field | URL |
|---|---|
| Github repository | https://github.com/skm-edu4/apl-logistics-delivery-performance-analysis |
| Research paper | https://skm-edu4.github.io/apl-logistics-delivery-performance-analysis/research_paper.html |
| Research paper (DOCX download) | https://skm-edu4.github.io/apl-logistics-delivery-performance-analysis/research_paper.docx |
| **Deployed project (Streamlit)** | https://apl-logistics-delivery-performance-analysis-4ddfrk88uud2fclbp8.streamlit.app/ |
| **Project explanation video** | https://youtu.be/oTTf7AzhvFE |
| **Internship experience & feedback video** | https://www.youtube.com/shorts/2CYnXpKRbak |
| Executive summary (HTML) | https://skm-edu4.github.io/apl-logistics-delivery-performance-analysis/executive_summary.html |
| Project site (landing page) | https://skm-edu4.github.io/apl-logistics-delivery-performance-analysis/ |

### Deploying the dashboard (Streamlit Community Cloud)

The repository is zero-config: the root `app.py` shim is the default main-file
path, `requirements.txt` pins compatible versions, and the 8.5 MB gzipped
dataset ships in-repo so a fresh clone runs without the raw source.

1. Open **https://share.streamlit.io** → **Sign in with GitHub**
2. **Deploy an app** → Repository: `skm-edu4/apl-logistics-delivery-performance-analysis`
3. Branch: `main` · Main file path: `app.py` (leave default) · **Deploy**
4. First build takes ~2–4 minutes (dependency install + 8.5 MB dataset download)

**This project's live deployment:** https://apl-logistics-delivery-performance-analysis-4ddfrk88uud2fclbp8.streamlit.app/

> Because the source repository is public, the deployed app is public by
> default. If a deployment ever lands private, set it public from the app's
> **Share → "Make this app public"**, or App settings → **Sharing** → *"This app
> is public and searchable"*.

---

## 🚀 Quick start

```bash
cd ~/apl-logistics-analysis

# 1. create environment + install dependencies
python3 -m venv venv
./venv/bin/pip install -r requirements.txt

# 2. clean & validate the raw data
./venv/bin/python src/clean.py

# 3. compute every KPI, table and figure
./venv/bin/python src/analyze.py

# 4. launch the dashboard  ->  http://localhost:8501
./venv/bin/streamlit run app/app.py

# 5. rebuild the paper & executive summary (Markdown + Word)
./venv/bin/python src/build_docs.py

# 6. run the dashboard smoke tests
./venv/bin/python tests/test_app.py
```

> The cleaning step reads the source from `/Users/skm/Downloads/APL_Logistics.csv`. If the file moves, edit the `RAW` constant at the top of `src/clean.py`.

---

## 🗂️ Project structure

```
apl-logistics-analysis/
├── README.md                      ← this file
├── requirements.txt
├── app.py                         ← Streamlit Cloud entry point (shim → app/app.py)
├── .streamlit/config.toml         ← headless / no-telemetry config
├── data/
│   ├── apl_logistics_clean.csv.gz ← UTF-8 analytic dataset (180,519 × 44), committed
│   ├── apl_logistics_clean.csv    ← uncompressed copy, generated locally (not in git)
│   └── cleaning_report.json       ← machine-readable validation report
├── src/
│   ├── clean.py                   ← cleaning, standardisation, validation
│   ├── analyze.py                 ← KPIs, diagnostics, figures, statistics
│   ├── build_docs.py              ← Markdown → DOCX document builder
│   └── build_web.py               ← Markdown → HTML for the GitHub Pages site
├── app/
│   └── app.py                     ← Streamlit dashboard
├── docs/                          ← GitHub Pages site (paper, summary, figures)
├── reports/
│   ├── research_paper.md / .docx  ← full EDA research paper
│   └── executive_summary.md / .docx
├── outputs/
│   ├── kpis.json                  ← all headline metrics
│   ├── figures/*.png              ← 15 publication figures
│   └── tables/*.csv               ← 15 analysis tables
└── tests/
    └── test_app.py                ← Streamlit AppTest smoke tests
```

---

## 📐 Analytical methodology

### 1. Data cleaning & validation

| Rule | Result |
|---|---|
| Encoding: source is Latin-1 (not UTF-8) → re-emitted UTF-8 | ✅ applied |
| Region labels standardised (`South of  USA `, `US Center `, `West of USA `) | ✅ 3 fixed |
| Markets renamed (`USCA` → *US & Canada*, `LATAM` → *Latin America*) | ✅ |
| Country names translated from Spanish to English + ISO-3 codes | ✅ 160/164 mapped |
| Missing values (`Customer Lname` 8, `Customer Zipcode` 3) | ✅ 0 remaining |
| Shipping durations validated as integers in 0–6 days | ✅ 0 violations |
| Exact duplicate rows | ✅ 0 |
| Cancelled orders quarantined from delivery KPIs | ✅ 7,754 excluded |
| `Delivery Status` vs sign of delay gap | ✅ **0 mismatches** |
| `Late_delivery_risk` vs `Delivery Status` | ✅ **0 mismatches** |

Analytical base: **172,765 delivered orders**.

### 2. Delivery gap calculation

```
Delivery Delay Gap = Days for shipping (real) − Days for shipment (scheduled)
```

| Gap | Class |
|---|---|
| `> 0` | Delayed |
| `= 0` | On-time |
| `< 0` | Early |

### 3. KPI framework

| KPI | Definition | Value |
|---|---|---|
| On-Time Delivery Rate (%) | gap ≤ 0 ÷ delivered orders | **42.71%** |
| Average Delivery Delay (Days) | mean gap over delivered orders | **+0.565 d** |
| Late Delivery Risk Ratio | late ÷ delivered | **0.5729** |
| Shipping Mode Efficiency Index | 0.5 × on-time % + 0.5 × (1 − normalised mean gap) | **10.1 – 80.1** |
| Regional Delay Index | region late risk ÷ network late risk × 100 | **90.1 – 105.0** |

### 4. Statistical methods

Chi-square tests of independence, **Cramér's V** effect sizes (chi-square significance is inflated at n = 172,765), one-way ANOVA, Pearson correlation, and a deterministic promise-recalibration simulation.

---

## 🔑 Headline findings

| Metric | Value |
|---|---|
| On-time delivery rate | **42.71%** (strict on-time 18.64%, early 24.07%) |
| Late delivery rate / risk ratio | **57.29% / 0.5729** |
| Average delay (all / late-only) | **+0.565 d / +1.618 d** |
| Order value behind schedule | **$18.08M of $31.64M (57.1%)** |
| Profit on delayed orders | **$2.14M of $3.81M (56.2%)** |
| Most common outcome | **+1 day late — 33.6% of all orders** |

**Delay is a shipping-mode and promise-calibration problem, not a geography or customer problem.**

| Driver | Cramér's V | Verdict |
|---|---|---|
| **Shipping mode / promised window** | **0.482** | **Large** |
| Order country | 0.058 | Small |
| Order region | 0.021 | Negligible |
| Product category | 0.016 | Negligible (p = 0.581) |
| Global market | 0.007 | Negligible (p = 0.099, n.s.) |
| Payment type | 0.006 | Negligible (p = 0.158, n.s.) |
| **Customer segment** | **0.004** | **Negligible (p = 0.350, n.s.)** |

- **First Class** promises 1 day but always takes exactly 2 days → **100% structurally late**.
- **Second Class** promises 2 days but averages 3.993 days — the same transit time as **Standard Class** (3.994 days, promise 4 days).
- **First + Second Class = 34.9% of volume but 54.1% of all delays.**
- **Recalibrating the promise table lifts on-time performance from 42.71% → 68.46% (+25.75 pp)** at configuration cost only.

---

## 📊 Streamlit dashboard modules

| Tab | Contents |
|---|---|
| 📊 **Delivery Performance Overview** | 5 KPI cards, status donut, delay-gap histogram, class scorecards, promise-vs-risk line |
| ⚠️ **Delay Risk Analysis** | `late_delivery_risk` split, gap histogram by status, risk-driver ranking, order-stage & payment-type diagnostics |
| 🚚 **Shipping Mode Comparison** | mode KPI table, efficiency index, scheduled-vs-actual bars, SLA compliance, stacked outcome mix |
| 🌍 **Regional & Market Heatmaps** | region × market heatmap, top/bottom delay index, **interactive world choropleth**, geo scatter, market efficiency, country table |
| 👥 **Customer Segment Impact** | segment scorecards, outcome mix, segment × mode SLA heatmap, profit-at-risk |
| 🗂️ **Data Explorer** | aggregated table or raw records, with CSV download |

**Filters (sidebar):** shipping mode · order region · market · customer segment · order country · scheduled-commitment slider · reset.

> **On the date-range selector:** the source extract contains **no date or timestamp column** (no order date, despatch date or delivery date), so a calendar date filter cannot be implemented without fabricating data. A *scheduled delivery commitment (days)* slider is provided as the temporal proxy, and this limitation is documented in §6 of the research paper. Every other required filter is fully functional.

---

## 📈 Output reference

| Output | Path |
|---|---|
| Headline KPIs | `outputs/kpis.json` |
| KPI definitions table | `outputs/tables/kpi_summary.csv` |
| Shipping mode efficiency | `outputs/tables/shipping_mode_efficiency.csv` |
| Mode delay concentration | `outputs/tables/mode_delay_concentration.csv` |
| Regional delay index | `outputs/tables/regional_delay_index.csv` |
| Market efficiency | `outputs/tables/market_efficiency.csv` |
| Country delay index | `outputs/tables/country_delay_index.csv` |
| Customer segment impact | `outputs/tables/customer_segment_impact.csv` |
| Driver effect sizes (Cramér's V) | `outputs/tables/driver_effect_sizes.csv` |
| Promise recalibration scenario | `outputs/tables/promise_recalibration.csv` |
| Promise vs risk | `outputs/tables/promise_vs_risk.csv` |
| Category / department / payment / order-status delay | `outputs/tables/*.csv` |
| 15 figures | `outputs/figures/*.png` |

---

## ✅ Verification

```bash
./venv/bin/python tests/test_app.py
```

Runs the dashboard through Streamlit's `AppTest` harness: initial render, all six tabs, filter changes and the empty-state guard.

```
Initial render OK.
Filter (shipping mode) OK — metrics: 8 charts: 19
Region filter OK — metrics: 8
Sparse filter OK — warning shown: True | stopped cleanly: True
ALL SMOKE TESTS PASSED
```

---

## ⚠️ Limitations

1. **No temporal dimension** — no date fields, so no seasonality, trend or day-of-week analysis.
2. **No order identifier** — order-level grouping beyond exact-row matching is not possible.
3. **`late_delivery_risk` is a retrospective outcome**, not a forward-looking risk score (deterministic from the delay gap for delivered orders). Any predictive model must be rebuilt from *pre-despatch* features.
4. **Small-sample instability at country level** — minimum-order thresholds are applied (≥100 in dashboard, ≥200 in paper tables).
5. **Cancelled orders (4.30%) excluded** from delivery KPIs by design.
6. **Associational, not causal** — the recalibration figure is a deterministic simulation on observed data.

---

*Baseline for the next phase: 42.71% on-time · +0.565 days average delay · 0.5729 late risk ratio · $2.14M profit behind schedule — across 172,765 delivered orders.*
