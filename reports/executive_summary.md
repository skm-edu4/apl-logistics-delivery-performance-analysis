# Executive Summary

## Delivery Performance, Delay Risk and Logistics Efficiency in Global Supply Chain Operations

**Organisation:** APL Logistics (KWE Group)  
**Prepared for:** Government stakeholders and policy audiences  
**Evidence base:** 180,519 order records covering 164 countries, 23 order regions, 5 global markets and 4 shipping modes  
**Companion deliverables:** Full research paper (technical EDA, statistics, recommendations) and a live Streamlit analytics dashboard

---

### Why this matters

Delivery reliability is not only a commercial metric. For a national trade and logistics ecosystem, delivery performance is a direct input into **export competitiveness, customs and border efficiency, small-business market access and investor confidence**. When promises made to customers are systematically missed, the cost is absorbed by businesses, by consumers and ultimately by the wider trade system: higher buffer stock, higher working-capital requirements, weaker contract enforcement and lower trust in cross-border fulfilment.

This study measures, for the first time, how APL Logistics' global order-to-delivery operation actually performs against the promises it makes, where the delay is concentrated, and — critically — what is actually causing it.

---

### What we measured

Every shipment was classified using a signed **Delivery Delay Gap**:

> **Delay Gap = actual shipping days − scheduled shipping days**

- **Positive** → delivered late
- **Zero** → delivered on time
- **Negative** → delivered early

Cancelled orders (4.30% of records) were excluded because they never reached the customer. This leaves **172,765 delivered orders** as the analytical base. All source data was cleaned, encoding-corrected, geography-standardised and validated: **zero** invalid duration values, **zero** status/gap contradictions, **zero** duplicate records.

---

### Headline findings

| Indicator | Result | Plain-language meaning |
|---|---|---|
| **On-time delivery rate** | **42.71%** | Fewer than half of all shipments arrive by the promised date |
| Late delivery risk ratio | **0.5729** | 57.29% of deliveries miss their promise |
| Average delivery delay | **+0.565 days** | The network runs about half a day behind, on average |
| Average delay when late | **+1.618 days** | When it fails, it fails by roughly a day and a half |
| Order value behind schedule | **$18.08M of $31.64M (57.1%)** | Delay tracks revenue almost exactly — it is not confined to low-value goods |
| Profit on delayed orders | **$2.14M of $3.81M (56.2%)** | More than half of earned profit is attached to late shipments |
| Largest single delay category | **+1 day (33.6% of all orders)** | The dominant failure is "one day later than promised" |

The network is **not** suffering from catastrophic breakdowns: 92.2% of orders arrive within two days of schedule and 24.07% arrive *early*. The problem is **pervasive, shallow and structural** — a scheduling-precision failure rather than a capacity failure.

---

### What is actually causing the delay

We tested every plausible explanation — geography, market, customer type, product, payment method and order stage — and measured not only statistical significance but **effect size** (Cramér's V), because with 172,765 records almost everything can appear "significant".

| Potential cause | Effect size (Cramér's V) | Verdict |
|---|---|---|
| **Shipping mode / promised delivery window** | **0.482** | **Large — the dominant cause** |
| Order country | 0.058 | Small |
| Order region | 0.021 | Negligible |
| Product category | 0.016 | Negligible (p = 0.581) |
| Order stage | 0.011 | Negligible |
| Global market | 0.007 | Negligible (p = 0.099 — not significant) |
| Payment type | 0.006 | Negligible (p = 0.158 — not significant) |
| **Customer segment (Consumer / Corporate / Home Office)** | **0.004** | **Negligible (p = 0.350 — not significant)** |

**One factor dominates all others by an order of magnitude: the shipping mode — and therefore the delivery promise attached to it.**

The mechanism is concrete and identifiable:

- **First Class** promises 1 day but *always* takes exactly 2 days → **100% structurally late**, 0% on-time, with no possible operational remedy under the current promise.
- **Second Class** promises 2 days but averages **3.993 days** — statistically identical to **Standard Class**, which averages **3.994 days** and promises 4 days. Customers buying an expedited service receive standard transit time against a promise kept only 20.17% of the time.
- **First Class + Second Class** carry **34.9% of all volume but generate 54.1% of all delays** (1.75× and 1.39× their volume share respectively).

By contrast, the geographic and commercial dimensions are nearly flat: the entire spread across 23 regions is **90.1 to 105.0** on a 100-point index; across five global markets it is **4.7 percentage points** and not statistically significant; across customer segments it is **0.51 percentage points** and not statistically significant.

**Premium and enterprise customers are not being differentially penalised — they are exposed to exactly the same delay regime as everyone else**, because the same mismeasured shipping modes are being selected for them. SLA exposure is therefore created at the point of order capture, not by customer tier.

---

### The prize: an immediately actionable fix

We simulated resetting each shipping mode's commitment to its own achievable transit time:

| Scenario | On-time rate | Improvement |
|---|---|---|
| Current promise table | **42.71%** | — |
| Promise set to each mode's median actual transit time | 65.88% | **+23.17 pp** |
| **Promise set to each mode's mean actual transit time** | **68.46%** | **+25.75 pp** |
| Promise set to 90th percentile (upper bound) | 100.00% | +57.29 pp |

**Correcting the promise table alone — First Class to 2 days, Second Class to 4 days, Same Day to 1 day, Standard Class to 4 days — lifts measured on-time performance from 42.71% to 68.46%, a gain of 25.75 percentage points, at configuration cost only.**

Two honest qualifications:

1. This fixes **measurement and commitment integrity**, not physical transit speed. It removes promises that can never be met, stops penalties accruing against impossible targets, and restores credibility in the promise given to customers.
2. Reaching a 90%+ standard subsequently requires genuine transit-time reduction — which this analysis has now scoped and baselined.

**The sequence is: make the promise achievable first, then make the promise tighter.**

---

### Recommendations

| Priority | Action | Cost | Timing |
|---|---|---|---|
| **1** | **Recalibrate the promise table** per shipping mode to achievable transit times | Configuration only | Immediate |
| **2** | **Stand up routine delay-gap monitoring** using the delivered dashboard — track on-time rate, average gap and mode efficiency index weekly | Near zero | Immediate |
| **3** | **Review the Second Class value proposition** — it offers no speed advantage over Standard Class but carries a promise met only 20% of the time | Commercial review | 0–3 months |
| **4** | **Make mode selection an SLA-aware front-end rule** so that contracts with tighter windows are routed to *achievable* fast modes, not merely fast-promise modes | Rule engine | 1–3 months |
| **5** | **Target the "+1 day" failure**, which is 58.6% of all delays, on the three highest-volume lanes (Central America, Western Europe, South America = 39.2% of late orders) | Operational | 3–6 months |
| **6** | **Rebuild the transit-time baseline per lane** before attempting to tighten promises again | Analytics | 3–6 months |

---

### Policy and wider-system relevance

- **Trade facilitation.** Predictable delivery windows are a core component of logistics performance. Eliminating structurally-unmeetable promises is a low-cost, high-credibility improvement to the reliability of cross-border fulfilment out of this network.
- **Measurement before intervention.** The study demonstrates that regional and market-level escalation programmes would target a factor explaining roughly **2%** of the variance explained by shipping mode. Evidence-based prioritisation avoids dispersing effort across low-leverage interventions.
- **Consumer protection and SME access.** Because delay is uniform across customer tiers, small and home-office buyers — who have least capacity to absorb buffer stock and working-capital float — carry the same delay burden as the largest accounts. A single front-end routing rule addresses this uniformly.
- **Foundation for the next phase.** This analysis defines the target variable, the measurement rules and the data-quality boundaries required before any predictive or optimisation model can be validly deployed. The current `late_delivery_risk` field is a retrospective outcome, not a forward-looking risk score, and must be redefined from pre-despatch features before prediction is attempted.

---

### Deliverables provided

1. **Research paper** — full exploratory data analysis, statistical testing, effect-size diagnosis, limitations and prioritised recommendations (Markdown + Word): https://skm-edu4.github.io/apl-logistics-delivery-performance-analysis/research_paper.html
2. **Live Streamlit dashboard** — six interactive modules: delivery performance overview, delay risk analysis, shipping mode comparison, regional and market heatmaps, customer segment impact, data explorer; with filters for shipping mode, region, market, customer segment and country, plus downloadable data extracts: https://apl-logistics-delivery-performance-analysis-4ddfrk88uud2fclbp8.streamlit.app/
3. **Executive summary** — this document (Markdown + Word): https://skm-edu4.github.io/apl-logistics-delivery-performance-analysis/executive_summary.html
4. **Reproducible pipeline** — cleaning, validation, KPI computation and figure generation as documented Python scripts with a machine-readable cleaning report and a full KPI/analysis table set: https://github.com/skm-edu4/apl-logistics-delivery-performance-analysis

---

*Baseline for the next phase: 42.71% on-time, +0.565 days average delay, 0.5729 late risk ratio, $2.14M profit behind schedule — measured across 172,765 delivered orders.*
