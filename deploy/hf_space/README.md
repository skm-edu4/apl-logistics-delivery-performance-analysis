---
title: APL Logistics — Delivery Performance & Delay Risk
emoji: 📦
colorFrom: blue
colorTo: green
sdk: streamlit
sdk_version: 1.67.0
python_version: "3.11"
pinned: false
tags:
  - supply-chain
  - logistics
  - analytics
  - streamlit
  - eda
  - delay-risk
  - kwe
license: mit
---

# 📦 APL Logistics — Delivery Performance, Delay Risk & Logistics Efficiency

Interactive analytics dashboard for **Delivery Performance, Delay Risk, and Logistics
Efficiency Analysis in Global Supply Chain Operations** — APL Logistics (KWE Group).

**Source dataset:** 180,519 order records · 164 countries · 23 order regions ·
5 global markets · 4 shipping modes
**Analytical base:** 172,765 delivered orders (7,754 cancelled orders excluded from
service-level KPIs)

---

## 🔑 Headline results

| KPI | Value |
|---|---|
| On-time delivery rate | **42.71%** |
| Late delivery risk ratio | **0.5729** (57.29% late) |
| Average delivery delay | **+0.565 days** (+1.618 d when late) |
| Order value behind schedule | **$18.08M of $31.64M (57.1%)** |
| Profit on delayed orders | **$2.14M of $3.81M (56.2%)** |
| Shipping mode efficiency index | 10.1 – 80.1 |
| Regional delay index | 90.1 – 105.0 |

## 🔎 The finding that matters

**Delay is a shipping-mode and promise-calibration problem — not a geography, customer
or product problem.**

| Driver | Cramér's V | Verdict |
|---|---|---|
| **Shipping mode / promised window** | **0.482** | **Large** |
| Order country | 0.058 | Small |
| Order region | 0.021 | Negligible |
| Product category | 0.016 | Negligible (p = 0.581) |
| Global market | 0.007 | Negligible (p = 0.099, n.s.) |
| Payment type | 0.006 | Negligible (p = 0.158, n.s.) |
| **Customer segment** | **0.004** | **Negligible (p = 0.350, n.s.)** |

- **First Class** promises 1 day but *always* takes exactly 2 days → **100% structurally late**.
- **Second Class** promises 2 days but averages **3.993 days** — the same real transit
  time as **Standard Class** (3.994 days, promise 4 days).
- **First + Second Class = 34.9% of volume but 54.1% of all late orders.**
- **Recalibrating the promise table lifts on-time performance from 42.71% → 68.46%
  (+25.75 pp)** at configuration cost only.

## 📊 Dashboard modules

| Tab | Contents |
|---|---|
| 📊 Delivery Performance Overview | 5 KPI cards, status donut, delay-gap histogram, class scorecards, promise-vs-risk line |
| ⚠️ Delay Risk Analysis | `late_delivery_risk` split, gap histogram by status, risk-driver ranking, order-stage & payment diagnostics |
| 🚚 Shipping Mode Comparison | mode KPI table, efficiency index, scheduled-vs-actual bars, SLA compliance, stacked outcome mix |
| 🌍 Regional & Market Heatmaps | region × market heatmap, top/bottom delay index, **interactive world choropleth**, geo scatter, market efficiency, country table |
| 👥 Customer Segment Impact | segment scorecards, outcome mix, segment × mode SLA heatmap, profit at risk |
| 🗂️ Data Explorer | aggregated table or raw records with CSV download |

**Filters:** shipping mode · order region · market · customer segment · order country ·
scheduled-commitment slider · reset.

> **Note on the date-range filter:** the source extract contains no date or timestamp
> column, so a calendar date filter cannot be implemented without fabricating data. A
> *scheduled delivery commitment (days)* slider is provided as the temporal proxy. All
> other required filters are fully functional.

## 🛠️ Methodology

1. **Cleaning & validation** — Latin-1 → UTF-8 encoding fix, region/market/country
   standardisation, missing-value handling, duration validation, cancelled-order
   quarantine. Result: **0 invalid durations, 0 duplicates, 0 status/gap mismatches,
   0 risk-flag mismatches**.
2. **Delivery gap** = `Days for shipping (real) − Days for shipment (scheduled)` →
   Delayed (`>0`) / On-time (`=0`) / Early (`<0`).
3. **KPIs** — on-time delivery rate, average delivery delay, late delivery risk ratio,
   shipping mode efficiency index, regional delay index.
4. **Statistics** — chi-square tests, **Cramér's V** effect sizes, one-way ANOVA,
   Pearson correlation, and a deterministic promise-recalibration simulation.

## 🔗 Related links

- **GitHub repository:** https://github.com/skm-edu4/apl-logistics-delivery-performance-analysis
- **Research paper:** https://skm-edu4.github.io/apl-logistics-delivery-performance-analysis/research_paper.html
- **Executive summary:** https://skm-edu4.github.io/apl-logistics-delivery-performance-analysis/executive_summary.html

## ▶️ Run locally

```bash
git clone https://github.com/skm-edu4/apl-logistics-delivery-performance-analysis.git
cd apl-logistics-delivery-performance-analysis
python3 -m venv venv && ./venv/bin/pip install -r requirements.txt
./venv/bin/python src/clean.py      # requires the raw source CSV
./venv/bin/python src/analyze.py
./venv/bin/streamlit run app/app.py
```

---

*Delay gap = actual − scheduled shipping days. Cancelled orders excluded from
service-level KPIs. Baseline: 42.71% on-time · +0.565 d average delay · 0.5729 late
risk ratio · $2.14M profit behind schedule.*
