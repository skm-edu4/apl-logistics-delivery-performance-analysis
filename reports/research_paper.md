# Delivery Performance, Delay Risk, and Logistics Efficiency Analysis in Global Supply Chain Operations

**Case organisation:** APL Logistics (KWE Group)  
**Scope:** Global multi-region order-to-delivery operations  
**Dataset:** `APL_Logistics.csv` — 180,519 order records, 40 source fields  
**Prepared for:** Internship project submission  
**Analytic stack:** Python (pandas, NumPy, SciPy, matplotlib, seaborn, Plotly), Streamlit

---

## Abstract

Large-scale logistics organisations lose margin, customer trust and contractual standing when delivery promises are missed, yet most teams still discover delay only after it has happened. This study builds a complete diagnostic intelligence layer over 180,519 order records from APL Logistics' global operations to measure delivery performance, quantify delay risk and isolate the drivers of logistics inefficiency. Deliveries are classified with a signed **Delivery Delay Gap** (actual − scheduled shipping days) and summarised through five project KPIs: on-time delivery rate, average delivery delay, late delivery risk ratio, shipping mode efficiency index and regional delay index. Results show an **on-time delivery rate of 42.71%**, an **average delay of +0.565 days** across all delivered orders (**+1.618 days** when late) and a **late delivery risk ratio of 0.5729**, placing **57.1% of order value ($18.08M of $31.64M)** and **56.2% of order profit ($2.14M of $3.81M)** behind schedule. A Cramér's V effect-size decomposition shows that delay is **not** a geography, customer or product problem: shipping mode alone explains the outcome (**V = 0.482, large**), while region (**V = 0.021**), market (**V = 0.007, p = 0.099**), customer segment (**V = 0.004, p = 0.350**), payment type (**V = 0.006, p = 0.158**) and product category (**V = 0.016, p = 0.581**) are negligible or non-significant. The mechanism is a mis-calibrated promise table: *First Class* commits to 1 day but always takes 2 days (**100% structurally late**), and *Second Class* commits to 2 days while averaging 3.99 days — the same real transit time as *Standard Class*, which commits to 4 days. Expedited modes carry 34.9% of volume but 54.1% of all late orders. A recalibration scenario in which each mode's commitment is set to its achievable mean transit time lifts the on-time rate from **42.71% to 68.46% (+25.75 percentage points)** with no capital expenditure. The study concludes with prioritised, cost-ranked recommendations and a live Streamlit dashboard for operational monitoring, establishing the baseline required before any predictive or optimisation model is deployed.

**Keywords:** delivery performance, delay risk, SLA compliance, shipping mode efficiency, supply chain analytics, logistics, Cramér's V, Streamlit.

---

## 1. Introduction

### 1.1 Background and context

In large-scale global logistics operations, three failure modes dominate the cost base:

- **Delivery delays create SLA violations and contractual penalties.** Every shipment that misses its committed window converts a service obligation into a financial and reputational liability.
- **Mismatch between planned and actual shipping time inflates cost.** Expedited capacity that is bought but not delivered, or buffer capacity that is never used, both destroy margin.
- **Inefficient shipping modes erode customer satisfaction.** Mode selection is the single most visible service decision a logistics team makes, and it is the one customers judge most quickly.
- **Regional bottlenecks are detected too late.** Without a standing measurement framework, geography is discovered as a problem only after service has already failed.

APL Logistics (KWE Group) handles high-volume, multi-region shipments, making delivery performance monitoring a prerequisite for operational excellence. The organisation already possesses detailed order and shipping data, but the data is not currently converted into measurement.

### 1.2 Problem statement

Despite having detailed order and shipping data, the organisation lacks:

1. clear measurement of on-time versus delayed deliveries;
2. an understanding of *why* shipments are delayed;
3. visibility into high-risk regions, markets and shipping modes; and
4. diagnostics that explain `late_delivery_risk`.

As a consequence, logistics teams operate **reactively rather than preventively** — delay is observed, not anticipated, and the corrective lever is never identified with evidence.

### 1.3 Objectives and research questions

| # | Objective | Research question |
|---|---|---|
| O1 | Establish a validated baseline of delivery performance | What is the on-time delivery rate and average delay across the network? |
| O2 | Quantify and locate delay risk | Which regions, markets, segments and modes carry the most delay? |
| O3 | Diagnose the drivers of `late_delivery_risk` | Which factors actually explain delay, and which only appear to? |
| O4 | Quantify the value at risk | How much order value and profit sits behind schedule? |
| O5 | Recommend operational interventions | What should be changed first, and what is the expected gain? |

This analysis is deliberately positioned as the **diagnostic first step** before deploying predictive or optimisation-based supply chain models: a model cannot be validated against a target variable that the organisation has not first defined, measured and understood.

---

## 2. Data and Methodology

### 2.1 Dataset

| Property | Value |
|---|---|
| Source file | `APL_Logistics.csv` |
| Records | 180,519 |
| Source fields | 40 (44 after derived fields) |
| Encoding of source | Latin-1 / CP-1252 (non-UTF-8) |
| Order regions | 23 |
| Countries | 164 |
| Global markets | 5 (Europe, Latin America, Pacific Asia, US & Canada, Africa) |
| Shipping modes | 4 (Standard Class, Second Class, First Class, Same Day) |
| Customer segments | 3 (Consumer, Corporate, Home Office) |
| Product categories / departments | 50 / 11 |
| Payment types | 4 (DEBIT, TRANSFER, PAYMENT, CASH) |

### 2.2 Data cleaning and validation

Cleaning is implemented as a reproducible pipeline (`src/clean.py`) that emits a machine-readable cleaning report (`data/cleaning_report.json`). Rules applied, in order:

1. **Encoding normalisation.** The source is not valid UTF-8 (byte `0xFA` occurs in Spanish place names). Records are read as Latin-1 and re-emitted as UTF-8 so that every downstream artefact — dashboard, charts, paper — renders identically.
2. **Region and market standardisation.** Three region labels contain stray double spaces and trailing whitespace (`South of  USA `, `US Center `, `West of USA `); these are collapsed and trimmed. Markets are renamed to readable form (`USCA` → *US & Canada*, `LATAM` → *Latin America*).
3. **Country vocabulary standardisation.** Country names arrive in Spanish (`México`, `Turquía`, `Brasil`, `Dinamarca`, `Noruega`, …). All labels are translated to English so that a single consistent geography vocabulary is used across dashboards and reports; 160 of 164 countries are additionally resolved to an ISO-3166 alpha-3 code for choropleth rendering.
4. **Missing values.** Only two fields contain nulls: `Customer Lname` (8 records) and `Customer Zipcode` (3 records). Surname is filled with `Unknown` and postcode with `0`; neither field enters any KPI, so the impact on results is nil.
5. **Shipping duration validation.** `Days for shipping (real)` and `Days for shipment (scheduled)` are validated as non-negative integers within the observed service range (0–6 days). **0 invalid values were found.**
6. **Duplicate removal.** 0 exact duplicate rows were found.
7. **Cancelled-order quarantine.** 7,754 records (4.30%) carry `Delivery Status = Canceled`. A cancelled shipment never reached the customer, so its delay gap is not a service-level observation. These records are retained in the dataset, excluded from all delivery KPIs, and reported separately.
8. **Consistency cross-checks (all passed):**

| Check | Result |
|---|---|
| `Delivery Status` agrees with the sign of the delay gap | **0 mismatches** |
| `Late_delivery_risk` equals `1{Delivery Status = Late delivery}` | **0 mismatches** |
| Shipping durations within valid range | **0 violations** |
| Exact duplicate rows | **0** |

The analytical base is therefore **172,765 delivered orders** (180,519 − 7,754 cancelled).

> **Note on zero-day values.** `Days for shipment (scheduled) = 0` occurs in exactly 9,737 records — precisely the *Same Day* service. This is a service-level definition, not missing data, and is retained. Likewise `Days for shipping (real) = 0` (5,080 records) denotes same-day despatch.

### 2.3 Delivery gap calculation and classification

```
Delivery Delay Gap = Days for shipping (real) − Days for shipment (scheduled)
```

| Gap | Class | Interpretation |
|---|---|---|
| `> 0` | **Delayed** | Delivered after the committed window |
| `= 0` | **On-time** | Delivered exactly on the committed window |
| `< 0` | **Early** | Delivered ahead of the committed window |

Two distinct on-time measures are reported because they answer different commercial questions:

- **On-time delivery rate (gap ≤ 0)** = 42.71% — *did the customer receive the order no later than promised?* This is the SLA-facing metric.
- **Strict on-time rate (gap = 0)** = 18.64% — *did the order land exactly on the promised day?* This measures schedule precision.

### 2.4 KPI framework

| KPI | Definition | Value |
|---|---|---|
| **On-Time Delivery Rate (%)** | Orders with gap ≤ 0 ÷ delivered orders | **42.71%** |
| **Average Delivery Delay (Days)** | Mean gap over delivered orders | **+0.565 d** |
| **Late Delivery Risk Ratio** | Late orders ÷ delivered orders | **0.5729** |
| **Shipping Mode Efficiency Index** | 0.5 × on-time rate + 0.5 × (1 − normalised mean gap), 0–100 | **10.1 – 80.1** |
| **Regional Delay Index** | Region late risk ÷ network late risk × 100 (100 = average) | **90.1 – 105.0** |

Supplementary metrics: strict on-time rate, early delivery rate, average delay among late orders only, delay concentration ratio, value and profit at risk.

### 2.5 Statistical methods

- **Chi-square test of independence** for association between each categorical driver and `late_delivery_risk`.
- **Cramér's V** as the effect size for each association, since chi-square significance is inflated by the very large sample (n = 172,765). Benchmarks: V ≥ 0.3 large, ≥ 0.1 medium, ≥ 0.05 small, otherwise negligible.
- **One-way ANOVA** on the delay gap across customer segments.
- **Pearson correlation** between scheduled and actual shipping days.
- **Scenario simulation** for promise-table recalibration (Section 4.7).

All computations are reproducible via `python src/clean.py && python src/analyze.py`.

---

## 3. Results

### 3.1 Overall delivery performance

| Metric | Value |
|---|---|
| Delivered orders analysed | 172,765 |
| Cancelled (excluded) | 7,754 (4.30%) |
| **On-time delivery rate (gap ≤ 0)** | **42.71%** |
| Strict on-time (gap = 0) | 18.64% |
| Early delivery (gap < 0) | 24.07% |
| **Late delivery (gap > 0)** | **57.29%** |
| **Average delivery delay (all orders)** | **+0.565 days** |
| Average delay when late | **+1.618 days** |
| Median delay gap | +1 day |
| **Late delivery risk ratio** | **0.5729** |
| Total order value | $31,644,665 |
| **Order value behind schedule** | **$18,082,555 (57.1%)** |
| Total order profit | $3,806,421 |
| **Profit on delayed orders** | **$2,140,052 (56.2%)** |

**More than half of the network's shipments miss their promise.** The baseline is materially below any reasonable service standard: 57.29% of delivered orders are late, and because late orders are also the majority of revenue, delay is not concentrated in low-value traffic — it tracks value almost exactly (57.1% of value versus 57.3% of orders).

![Delivery status composition](../outputs/figures/01_delivery_status.png)

*Figure 1 — Delivery status composition of the 172,765 delivered orders.*

### 3.2 Delay gap distribution

| Gap (days) | −2 | −1 | 0 | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|---|
| Orders | 20,873 | 20,719 | 32,196 | **57,957** | 27,551 | 6,772 | 6,697 |
| Share | 12.1% | 12.0% | 18.6% | **33.6%** | 15.9% | 3.9% | 3.9% |

The distribution is **unimodal and centred on +1 day**: the single most common outcome in the entire network is *"one day later than promised"*, accounting for 58.6% of all late orders. Delay is therefore **shallow but pervasive** — this is a scheduling-precision problem, not a catastrophic-failure problem. Only 7.8% of orders exceed two days of delay, and the maximum observed delay is four days.

![Distribution of the delivery delay gap](../outputs/figures/02_delay_gap_hist.png)

*Figure 2 — Distribution of the delivery delay gap. Green = early, blue = on time, red = late.*

### 3.3 Shipping mode efficiency analysis

| Shipping Mode | Orders | Volume share | On-time % | Late % | Early % | Avg gap (d) | Scheduled d | Actual d | **Efficiency Index** | Delay concentration |
|---|---|---|---|---|---|---|---|---|---|---|
| Standard Class | 103,153 | 59.7% | 60.23 | 39.77 | 40.32 | −0.006 | 4.00 | 3.994 | **80.1** | 0.69 |
| Same Day | 9,293 | 5.4% | 52.07 | 47.93 | 0.00 | +0.479 | 0.00 | 0.479 | **63.9** | 0.83 |
| First Class | 26,513 | 15.3% | **0.00** | **100.00** | 0.00 | +1.000 | 1.00 | **2.000** | **24.8** | **1.75** |
| Second Class | 33,806 | 19.6% | 20.17 | 79.83 | 0.00 | +1.993 | 2.00 | **3.993** | **10.1** | 1.39 |

*Delay concentration = share of all late orders ÷ share of volume. Values above 1.0 mean the mode produces delays disproportionately to its traffic.*

Four findings stand out.

**(a) First Class is structurally, not randomly, late.** Every one of the 26,513 First Class shipments takes **exactly 2 days** (zero variance), against a 1-day commitment. The mode therefore has a **0.00% on-time rate by construction** — no operational improvement inside the current promise table can ever move this KPI. This is a promise-definition defect, not an execution failure.

**(b) Second Class delivers no speed advantage.** Second Class averages **3.993 days** of actual transit; Standard Class averages **3.994 days** — statistically indistinguishable, and their full actual-day distributions are identical (2–6 days, approximately uniform). Yet Second Class commits to 2 days and Standard Class to 4. Customers paying for Second Class receive Standard Class transit time while being measured against a promise that is met only 20.17% of the time.

**(c) Expedited modes are the delay factory.** *First Class* + *Second Class* carry **34.9% of volume but generate 54.1% of all late orders** — a delay concentration ratio of 1.75× and 1.39× respectively. *Standard Class*, by contrast, absorbs 59.7% of volume while contributing only 41.4% of delays (0.69×).

**(d) Standard Class is the only mode with genuine schedule buffer**, delivering 40.32% of shipments early and 60.23% on time.

The mode effect is overwhelming and statistically decisive: **χ² = 40,058.7, df = 3, p < 0.001, Cramér's V = 0.482 (large)**.

![Mean delay gap and efficiency index by shipping mode](../outputs/figures/03_shipping_mode.png)

*Figure 3 — Mean delay gap (left) and shipping mode efficiency index (right).*

![Scheduled vs actual shipping time by mode](../outputs/figures/13_scheduled_vs_actual.png)

*Figure 4 — Scheduled versus actual shipping time by mode; the annotation shows the mean gap.*

![Delivery outcome mix by shipping mode](../outputs/figures/04_mode_status_mix.png)

*Figure 5 — Delivery outcome mix by shipping mode. First Class is 100% late by construction.*

![SLA compliance by shipping mode](../outputs/figures/14_sla_compliance.png)

*Figure 6 — SLA compliance (on-time delivery rate) by shipping mode against the network average.*

### 3.4 Regional and market diagnostics

| | Regional Delay Index |
|---|---|
| **Worst** | Central Africa **105.0** (39.85% on-time, +0.628 d) |
| 2nd / 3rd | Western Europe 102.2, South of USA 102.1 |
| Network average | 100.0 |
| **Best** | Canada **90.1** (48.40% on-time, +0.378 d) |
| **Spread (max − min)** | **14.9 points** |

The highest-volume regions are Central America (27,174 orders), Western Europe (25,867) and South America (14,184). The three largest contributors to total delay volume are Central America, Western Europe and South America, which together account for **39.2% of all late orders** — but this is largely a *volume* effect, not an intensity effect: Central America's delay index is 99.7, i.e. fractionally better than average.

**Market comparison:**

| Market | Orders | On-time % | Late risk % | Avg gap (d) | Market Delay Index |
|---|---|---|---|---|---|
| Europe | 48,090 | 42.31 | 57.69 | +0.569 | 100.7 |
| Pacific Asia | 39,585 | 42.62 | 57.38 | +0.569 | 100.2 |
| US & Canada | 24,627 | 42.59 | 57.41 | +0.575 | 100.2 |
| Latin America | 49,309 | 43.13 | 56.87 | +0.554 | 99.3 |
| Africa | 11,154 | 43.16 | 56.84 | +0.562 | 99.2 |

Markets are effectively identical: a **4.7-point** spread across five markets, with the association **not statistically significant (χ² = 7.8, df = 4, p = 0.099, V = 0.007)**. The intuitive hypothesis that "our regions are the bottleneck" is not supported by the data — the entire regional/market dimension moves the on-time rate by roughly ±1 percentage point around the 42.71% baseline.

Country-level indices are reported with a minimum sample threshold (≥100 orders in the dashboard, ≥200 in the paper tables) because small-denominator countries produce unstable indices — for example, two orders in Eritrea yield an index of 174.6, which is noise rather than signal.

![Late delivery risk heatmap: Order Region x Market](../outputs/figures/05_region_market_heatmap.png)

*Figure 7 — Late delivery risk (%) by order region and global market. The vertical gradient is far weaker than the within-mode contrast.*

![Highest and lowest regions by delay index](../outputs/figures/06_region_index.png)

*Figure 8 — Ten highest and ten lowest regions by regional delay index (dashed line = 100).*

![Market-wise logistics delay index](../outputs/figures/07_market_index.png)

*Figure 9 — Market-wise logistics delay index; all five markets sit within 4.7 points of one another.*

![Geographic distribution of delivery delay risk](../outputs/figures/08_geo_risk.png)

*Figure 10 — Geographic distribution of delivery delay risk across customer coordinates.*

### 3.5 Customer segment impact analysis

| Customer Segment | Orders | On-time % | Late risk % | Avg gap (d) | Segment Delay Index | Order profit |
|---|---|---|---|---|---|---|
| Home Office | 30,817 | 42.41 | 57.59 | +0.579 | 100.5 | highest exposure per order |
| Consumer | 89,420 | 42.69 | 57.31 | +0.566 | 100.0 | largest absolute exposure |
| Corporate | 52,528 | 42.92 | 57.08 | +0.557 | 99.6 | lowest relative exposure |

**Segment differences are real but immaterial.** The spread between the best and worst segment is **0.51 percentage points** of late risk. Both the ANOVA (**F = 2.044, p = 0.129**) and the chi-square test (**V = 0.004, p = 0.350**) fail to reject the null hypothesis of equal delay across segments.

This is an important negative result for SLA management: **premium and enterprise customers are not being differentially penalised by the current operation** — they are exposed to exactly the same delay regime as everyone else, because the same shipping modes are being used. SLA risk exposure is therefore a *mode-selection* decision made at order capture, not a customer-tier property.

![Delivery outcomes by customer segment](../outputs/figures/09_segment.png)

*Figure 11 — Delivery outcomes by customer segment; the three profiles are visually indistinguishable.*

![Late delivery risk by customer segment and shipping mode](../outputs/figures/10_segment_mode_heatmap.png)

*Figure 12 — Late delivery risk (%) by customer segment × shipping mode. Columns (mode) differ sharply; rows (segment) do not.* Where Corporate or Home Office contracts carry tighter windows, the exposure is created at the point the mode is chosen.

### 3.6 Diagnosis: what actually explains `late_delivery_risk`?

Because n = 172,765 makes almost everything "significant", effect sizes (Cramér's V) are reported alongside p-values:

| Rank | Driver | Levels | χ² | p-value | **Cramér's V** | Interpretation |
|---|---|---|---|---|---|---|
| 1 | **Shipping mode** | 4 | 40,058.7 | <0.001 | **0.4815** | **Large** |
| 2 | Scheduled commitment (days) | 4 | 40,058.7 | <0.001 | 0.4815 | Large *(same construct as mode)* |
| 3 | Order country | 164 | 573.6 | <0.001 | 0.0576 | Small |
| 4 | Order region | 23 | 76.6 | <0.001 | 0.0211 | Negligible |
| 5 | Product category | 50 | 46.4 | 0.581 | 0.0164 | Negligible |
| 6 | Order stage | 7 | 20.5 | 0.002 | 0.0109 | Negligible |
| 7 | Market | 5 | 7.8 | 0.099 | 0.0067 | Negligible *(n.s.)* |
| 8 | Department | 11 | 6.9 | 0.738 | 0.0063 | Negligible |
| 9 | Payment type | 4 | 5.2 | 0.158 | 0.0055 | Negligible *(n.s.)* |
| 10 | **Customer segment** | 3 | 2.1 | 0.350 | **0.0035** | Negligible *(n.s.)* |

**One driver dominates everything else by an order of magnitude.** Shipping mode (equivalently, the promised delivery window attached to that mode) has V = 0.482 — a *large* association by any conventional standard. Every other candidate explanation collapses to negligible or non-significant: **market, payment type, customer segment and product category are not statistically distinguishable from chance**, and region — though significant at n = 172,765 — explains roughly 2% of the association that mode explains.

The same conclusion is visible in the raw numbers. Late risk by payment type spans 56.63%–57.53% (0.9 pp); by order stage 55.59%–57.90% (2.3 pp); by product category 58.6%–62.6% (4.0 pp); by segment 57.08%–57.59% (0.5 pp). Against these near-flat lines, shipping mode ranges from **39.77% to 100.00%** — a 60-percentage-point span.

![What actually explains late_delivery_risk](../outputs/figures/15_effect_sizes.png)

*Figure 13 — Effect sizes (Cramér's V) for every candidate driver of `late_delivery_risk`. Shipping mode is the only large effect.*

![Late risk by payment type and order stage](../outputs/figures/11_payment_order_status.png)

*Figure 14 — Late risk by payment type and order stage; both are effectively flat around the network average.*

![Top product categories by delay risk](../outputs/figures/12_category_risk.png)

*Figure 15 — Top 12 product categories by delay risk; the entire span is 4 percentage points.*

**Corroborating evidence:** the correlation between scheduled and actual shipping days is only **r = 0.514**. The promise is only half-anchored to reality, which is precisely the signature of a commitment table set by commercial policy rather than by measured transit performance.

### 3.7 Promise recalibration scenario

If each mode's commitment is reset to an achievable quantile of its own observed transit time, the measured on-time rate changes as follows (no operational change, no capital cost — only the promise table changes):

| Scenario | On-time rate | Lift vs current |
|---|---|---|
| **Current promise table** | **42.71%** | — |
| Promise = mode median actual | 65.88% | +23.17 pp |
| **Promise = ceil(mode mean actual)** | **68.46%** | **+25.75 pp** |
| Promise = mode 90th percentile actual | 100.00% | +57.29 pp |

Concretely, setting *First Class* → 2 days, *Second Class* → 4 days, *Standard Class* → 4 days and *Same Day* → 1 day moves the network from 42.71% to **68.46% on time**.

Two caveats must be stated honestly:

1. **Recalibration fixes measurement, not transit.** It aligns the promise with achievable performance, removes structurally-unmeetable commitments, stops penalties being accrued against impossible targets, and restores customer trust in the promise. It does not make parcels move faster.
2. **The 90th-percentile option (100%) is a ceiling, not a recommendation** — a promise loose enough to be met 100% of the time is operationally useless and commercially uncompetitive. The **mean/median band (66–68%) is the defensible target**, with the remaining gap to a 90%+ standard requiring genuine transit-time reduction.

The two levers must therefore be pursued in sequence: **first make the promise achievable, then make the promise tighter.**

---

## 4. Discussion — key insights

**Insight 1 — Delay is a scheduling-precision problem, not a network-capacity problem.** With a maximum observed delay of four days, 92.2% of orders landing within two days of schedule, and 24.07% arriving *early*, the network has ample physical capability. What it lacks is an accurate commitment model. The average delay of +0.565 days is small in magnitude but large in incidence — it affects 57.29% of orders.

**Insight 2 — The expedited tier is mismeasured and over-penalised.** First Class is *always* two days against a one-day promise; Second Class is *functionally identical* to Standard Class in transit time but promises two days less. Together they convert 34.9% of traffic into 54.1% of failures. This is the highest-leverage defect in the entire dataset.

**Insight 3 — Geography is a weak lever and is being over-weighted.** Region index spans only 90.1–105.0; market differences are not significant (p = 0.099). Regional war-rooms and market-level escalation programmes would be aimed at a factor that explains ~2% of the variance that shipping mode explains.

**Insight 4 — Customer tier does not drive delay, but mode choice does.** Segments are statistically indistinguishable (p = 0.350). SLA risk for premium customers is therefore *chosen* at order capture whenever a fast mode with an unachievable promise is selected. This makes SLA protection a **front-end routing rule**, not a back-end escalation process.

**Insight 5 — The commercial exposure is proportional, not skewed.** 57.3% of orders, 57.1% of value and 56.2% of profit are all late. Delay is not hiding in discount or low-margin traffic; it is uniformly distributed across the book, so a systemic fix has a systemic payoff: **$2.14M of profit currently sits behind schedule.**

**Insight 6 — The "risk" flag is retrospective, not predictive.** `Late_delivery_risk` is, for delivered orders, a deterministic function of the delay gap (0 mismatches). It is an *outcome label*, not a forward-looking score. Any future predictive model must be built on features available **before** despatch (mode, origin, promise, day-of-week, carrier, lane) and must not be fed post-hoc fields, otherwise it will trivially re-derive the label and deliver no operational value.

---

## 5. Recommendations

Prioritised by expected impact divided by implementation cost.

| # | Recommendation | Evidence | Expected impact | Cost | Horizon |
|---|---|---|---|---|---|
| **R1** | **Recalibrate the promise table per shipping mode** — First Class → 2 d, Second Class → 4 d, Same Day → 1 d, Standard Class → 4 d | §3.7: 42.71% → 68.46% on time | **+25.8 pp on-time rate**; eliminates structurally-unmeetable commitments | Config change | **Immediate** |
| **R2** | **Re-price or retire the "Second Class" value proposition** — it has the same transit time as Standard Class (3.993 vs 3.994 d) but a 2-day promise and the worst efficiency index (10.1) | §3.3(b) | Removes a 79.83% late rate from 19.6% of volume; recovers customer trust | Commercial review | **0–3 months** |
| **R3** | **Make mode selection an SLA-aware decision at order capture** — when a customer segment or contract has a tighter window, route to an *achievable* fast mode rather than the fastest-promise mode | §3.5, §3.6 (segment V = 0.004) | Converts SLA protection from reactive escalation to a front-end rule | Rule engine | **1–3 months** |
| **R4** | **Stand up a standing delay-gap monitoring routine** using the delivered dashboard — track on-time rate, average gap and mode efficiency index weekly, with the Regional Delay Index as a secondary screen only | §3.4 (region V = 0.021) | Prevents regression; stops over-investment in low-leverage regional programmes | Near zero | **Immediate** |
| **R5** | **Attack the +1-day mode** — 58.6% of all delays are exactly one day. A one-day recovery on the top lanes (Central America, Western Europe, South America = 39.2% of late orders) is worth more than any regional restructuring | §3.2, §3.4 | Up to ~34 pp of the late-order mass addressed | Operational | **3–6 months** |
| **R6** | **Rebuild the transit-time baseline per lane** — r = 0.514 between scheduled and actual shows the promise is only half-anchored to measured performance | §3.6 | Prerequisite for tightening promises back toward 90%+ after R1 | Analytics | **3–6 months** |
| **R7** | **Before any predictive model: rebuild the label.** `late_delivery_risk` is a retrospective outcome. Define a pre-despatch risk score from pre-despatch features only | Insight 6 | Makes the next phase (prediction/optimisation) valid | Methodological | **Next phase** |

**Sequencing:** R1 and R4 are immediate, zero/low-cost and should be started at once. R2 and R3 address the structural cause in the following quarter. R5–R7 form the bridge into the predictive and optimisation phase that this diagnostic work precedes.

---

## 6. Limitations and threats to validity

1. **No temporal dimension.** The extract contains no order date, despatch date or delivery timestamp. Seasonality, day-of-week effects, trend and holiday peaks cannot be analysed, and the dashboard's date-range filter is therefore unavailable (a scheduled-commitment slider is provided instead). Any statement about *when* delay happens is out of scope for this dataset.
2. **No order identifier.** Without an `Order Id` field, order-level deduplication cannot be performed beyond exact row matching (0 found), and multi-line orders cannot be grouped.
3. **`late_delivery_risk` is an outcome, not a risk score.** It is deterministically derived from the delay gap for delivered orders (0 mismatches), so it cannot be used as a forward-looking target without redefinition.
4. **Small-sample instability at country level.** 164 countries with highly skewed volumes produce unstable indices below ~100 orders; thresholds are applied and the effect is documented.
5. **Cancelled orders (4.30%) are excluded** from delivery KPIs by design; if cancellation is delay-correlated, the reported on-time rate may be mildly optimistic.
6. **Single extract, no carrier/lane granularity.** Carrier identity, origin facility, customs events and hand-off timestamps are absent, so root causes below the mode level cannot be isolated.
7. **Encoding of the source.** The file is Latin-1 rather than UTF-8; all text fields were normalised, but any downstream consumer reading it as UTF-8 without the cleaning pipeline will produce corrupted geography labels.
8. **Causal claims are not supported.** All findings are associational (chi-square, ANOVA, effect sizes) plus a deterministic simulation. The recalibration scenario is arithmetic on observed data, not a controlled experiment; realised gains depend on the promise change not altering customer behaviour or mode mix.

---

## 7. Conclusion

This project establishes a **diagnostic intelligence layer** for APL Logistics' supply chain operations over 180,519 order records, delivering the measurement, geographic visibility and driver diagnostics that were previously missing.

The central finding is unambiguous: **delivery delay at APL Logistics is a shipping-mode and promise-calibration problem, not a geography, customer or product problem.** The network delivers a 42.71% on-time rate against a 57.29% late rate, with an average delay of +0.565 days, placing $18.08M of order value and $2.14M of profit behind schedule. Shipping mode alone carries a *large* effect size (Cramér's V = 0.482), while every other candidate driver — region (0.021), market (0.007, n.s.), customer segment (0.004, n.s.), payment type (0.006, n.s.) and product category (0.016, n.s.) — is negligible. The mechanism is concrete and fixable: *First Class* is structurally 100% late against a 1-day promise it never meets, and *Second Class* promises 2 days while physically taking the same 3.99 days as *Standard Class*. Correcting the promise table alone lifts measured performance to **68.46% on time (+25.75 pp)** at configuration cost only.

Operationally, this moves logistics teams from **reactive firefighting to data-driven operational control**: delay is now measured against a validated baseline, located with correct effect sizes, attributed to a single dominant lever, and quantified in currency. The live Streamlit dashboard converts this into a standing monitoring capability across all five project modules — delivery performance overview, delay risk analysis, shipping mode comparison, regional and market heatmaps, and customer segment impact — with interactive filtering by mode, region, market, segment and country.

Finally, and deliberately, this work defines and validates the target variable, the measurement rules and the data-quality boundaries that the **next phase requires**: because `late_delivery_risk` is a retrospective outcome rather than a genuine risk score, any predictive or optimisation model must be built from pre-despatch features against a redefined label. That is the correct and only sound point at which to begin.

---

## Appendix A — Reproducibility

| Artefact | Path |
|---|---|
| Raw source data | `~/Downloads/APL_Logistics.csv` |
| Cleaning pipeline | `src/clean.py` → `data/apl_logistics_clean.csv`, `data/cleaning_report.json` |
| Analytical engine | `src/analyze.py` → `outputs/kpis.json`, `outputs/tables/*.csv`, `outputs/figures/*.png` |
| Streamlit dashboard | `app/app.py` |
| Dashboard smoke tests | `tests/test_app.py` |
| Document builder | `src/build_docs.py` → `reports/*.md`, `reports/*.docx` |
| KPI definitions table | `outputs/tables/kpi_summary.csv` |
| Effect sizes | `outputs/tables/driver_effect_sizes.csv` |
| Recalibration scenario | `outputs/tables/promise_recalibration.csv` |

**Run order**

```bash
python src/clean.py        # 1. clean & validate
python src/analyze.py      # 2. KPIs, tables, figures
streamlit run app/app.py   # 3. dashboard
python src/build_docs.py   # 4. paper + executive summary (MD & DOCX)
```

## Appendix B — Figure index

| # | Figure | Section |
|---|---|---|
| 1 | Delivery status composition | 3.1 |
| 2 | Distribution of the delivery delay gap | 3.2 |
| 3 | Mean delay gap & efficiency index by shipping mode | 3.3 |
| 4 | Delivery outcome mix by shipping mode | 3.3 |
| 5 | Late delivery risk — Order Region × Market heatmap | 3.4 |
| 6 | Highest / lowest regions by delay index | 3.4 |
| 7 | Market-wise logistics delay index | 3.4 |
| 8 | Geographic distribution of delay risk | 3.4 |
| 9 | Delivery outcomes by customer segment | 3.5 |
| 10 | Late risk — Segment × Shipping mode | 3.5 |
| 11 | Late risk by payment type and order stage | 3.6 |
| 12 | Top 12 product categories by delay risk | 3.6 |
| 13 | Scheduled vs actual shipping time by mode | 3.3 |
| 14 | SLA compliance by shipping mode | 3.3 |
| 15 | What actually explains `late_delivery_risk` (Cramér's V) | 3.6 |

*All figures are generated by `src/analyze.py` into `outputs/figures/`.*

---

## Data, code and live artefacts

| Artefact | Location |
|---|---|
| Source code, pipeline and tests | https://github.com/skm-edu4/apl-logistics-delivery-performance-analysis |
| Live interactive dashboard | https://apl-logistics-delivery-performance-analysis-4ddfrk88uud2fclbp8.streamlit.app/ |
| This paper (HTML) | https://skm-edu4.github.io/apl-logistics-delivery-performance-analysis/research_paper.html |
| This paper (Word) | https://skm-edu4.github.io/apl-logistics-delivery-performance-analysis/research_paper.docx |
| Executive summary | https://skm-edu4.github.io/apl-logistics-delivery-performance-analysis/executive_summary.html |

The repository ships the full reproducible pipeline (`src/clean.py`,
`src/analyze.py`, `src/build_docs.py`, `src/build_web.py`), the machine-readable
cleaning report, all 15 analysis tables and all 15 figures, plus an AppTest
smoke-test suite (`tests/test_app.py`).
