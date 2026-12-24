# Video Script 1 — Project Explanation Video

**Purpose:** Walk through the project — what it does and how it was built.
**Target length:** 8–10 minutes
**Recording tool:** QuickTime (File → New Screen Recording) or OBS Studio (free)
**Upload:** YouTube → **Unlisted** → copy the `https://youtu.be/...` link

---

## Pre-flight checklist (2 minutes before recording)

- [ ] Close Slack, mail, notifications (do **not** disturb on)
- [ ] Dashboard already open at `http://localhost:8501` and fully loaded
- [ ] Terminal open with the project folder visible
- [ ] Browser bookmarks bar hidden (⌘⇧B) for a clean frame
- [ ] Display resolution 1080p or higher; browser zoom at 100%
- [ ] Speak 30–40% slower than conversational pace; pause 1s between sections
- [ ] Phone on silent; record audio test first

**Frame layout:** split screen — browser (dashboard) on the right two-thirds,
terminal/editor on the left third. For paper sections, switch to the full browser.

---

## SCENE 1 — Hook & title (0:00 – 0:35)

**ON SCREEN:** Dashboard landing tab, full KPI row visible.

> "This is a delivery performance and delay risk analysis of a global logistics
> operation — 180,519 orders across 164 countries. The headline number: only
> **42.71%** of shipments arrive on or before the promised date, and **57%** of them
> are late. But the most interesting part isn't *that* deliveries are late — it's
> *why*. In this video I'll show you what the project does, what it found, and how
> I built it, end to end."

**ON SCREEN:** slowly scroll down the KPI cards while speaking.

---

## SCENE 2 — What the project is (0:35 – 1:20)

**ON SCREEN:** GitHub repository page (`https://github.com/skm-edu4/apl-logistics-delivery-performance-analysis`)

> "The project has four deliverables. **One**, a data pipeline that cleans and validates
> the raw source file. **Two**, a full diagnostic analysis — the KPIs, the statistics,
> the fifteen figures. **Three**, this live Streamlit dashboard. **Four**, a research
> paper and an executive summary, published as a website and as Word documents."

**ON SCREEN:** point at each folder in the repo file list as you name it — `src/`,
`app/`, `reports/`, `outputs/`.

> "Everything is reproducible with three commands. Let me show you."

---

## SCENE 3 — How it's built: the pipeline (1:20 – 3:10)

**ON SCREEN:** Terminal

```bash
python src/clean.py
```

> "Step one is cleaning. And this dataset needed real work — the file is **Latin-1
> encoded, not UTF-8**, so Spanish place names like *México* and *Cortés* came through
> as mojibake. Three region labels had double spaces and trailing whitespace. Country
> names were in Spanish. I translated all 164 countries to English, added ISO codes so
> I could draw a world map, standardised the regions and markets, and handled the
> eight missing surnames."

**ON SCREEN:** terminal output showing the cleaning report — highlight the four
validation lines.

> "The important part is the validation. **Zero** invalid duration values, **zero**
> duplicate rows, and — critically — **zero contradictions**: the delivery status
> agrees with the sign of the computed delay gap on every single record, and the
> `late_delivery_risk` flag agrees with the delivery status on every record. I also
> quarantined 7,754 cancelled orders, because a cancelled shipment never reached the
> customer, so it isn't a service-level observation. That leaves **172,765 delivered
> orders** as the analytical base."

**ON SCREEN:**

```bash
python src/analyze.py
```

> "Step two computes every KPI, every table and all fifteen figures, and writes them
> to `outputs/` so the dashboard and the paper read from one single source of truth."

**ON SCREEN:** `ls outputs/tables outputs/figures` — show the file list.

---

## SCENE 4 — The core metric (3:10 – 4:15)

**ON SCREEN:** Research paper §2.3, or dashboard **Delay Risk Analysis** tab.

> "Everything rests on one metric — the **delivery delay gap**. Actual shipping days
> minus scheduled shipping days. Positive means late, zero means on time, negative
> means early. That single signed number drives every KPI in the project: the on-time
> rate, the average delay, the risk ratio, and both of the composite indices."

**ON SCREEN:** dashboard **Delivery Performance Overview** — the delay-gap histogram.

> "Look at the distribution. It's unimodal and centred on **plus one day**. The single
> most common outcome in this entire network is *one day later than promised* — that's
> 33.6% of all orders, and 59% of all delays. Only 7.8% exceed two days, and the
> maximum is four. So this isn't a capacity or breakdown problem. It's a **scheduling
> precision** problem — shallow, but it affects more than half of everything."

---

## SCENE 5 — Shipping mode comparison (4:15 – 5:45)

**ON SCREEN:** Dashboard → **🚚 Shipping Mode Comparison** tab.

> "Now the diagnosis. If I compare the four shipping modes, three things jump out."

**ON SCREEN:** point at the First Class row (0.00% on-time, 100% late).

> "**First Class is structurally late.** It promises one day. It takes exactly two
> days — every single time, zero variance. So its on-time rate is *zero percent by
> construction*. No operational improvement can ever move that number, because the
> promise itself is wrong."

**ON SCREEN:** point at Second Class vs Standard Class — the scheduled-vs-actual bars.

> "**Second Class gives you no speed advantage.** It averages 3.993 days of actual
> transit. Standard Class averages 3.994 days. That's identical. But Second Class
> *promises* two days and Standard Class *promises* four. So customers buying an
> expedited service get standard transit time against a promise that's only met 20%
> of the time."

**ON SCREEN:** the stacked outcome mix chart.

> "Put together, First and Second Class carry **35% of the volume but generate 54% of
> all the delays**. Standard Class, meanwhile, delivers 40% of its shipments *early*.
> That's the delay factory, and it's a promise problem, not an execution problem."

---

## SCENE 6 — Testing the obvious hypotheses (5:45 – 7:15)

**ON SCREEN:** Research paper §3.6 table — the Cramér's V effect sizes.

> "The obvious next question is: *where* is the delay? Which region, which market,
> which customers? So I tested every candidate driver with chi-square tests. But here's
> the thing — with 172,765 records, almost everything comes back *statistically
> significant*. So I also computed **Cramér's V**, the effect size, which tells you how
> much the factor actually matters, not just whether it's distinguishable from zero."

**ON SCREEN:** read down the table.

> "Shipping mode: **0.482 — a large effect**. Order region: 0.021. Global market:
> 0.007, and not even significant. Payment type: 0.006, not significant. And customer
> segment — Consumer, Corporate, Home Office — **0.004, p equals 0.350**. Not
> significant at all."

**ON SCREEN:** Dashboard → **🌍 Regional & Market Heatmaps** tab, then **👥 Customer
Segment Impact** tab.

> "The regional index only spans 90 to 105 — that's about a one percentage point swing
> around the baseline. The five global markets are within 4.7 points of each other.
> And the three customer segments are within half a percentage point of each other.
> So a regional war room or a market-level escalation programme would be aiming at a
> factor that explains roughly **two percent** of what shipping mode explains.
> That's the value of effect sizes — they stop you solving the wrong problem."

---

## SCENE 7 — The quantified fix (7:15 – 8:20)

**ON SCREEN:** Research paper §3.7 — the recalibration table.

> "Which brings me to the fix. If I reset each mode's commitment to its own achievable
> transit time — First Class to two days, Second Class to four, Same Day to one — the
> on-time rate goes from **42.71% to 68.46%**. That's **plus 25.75 percentage points**,
> from a configuration change, with no capital expenditure."

**ON SCREEN:** dashboard KPI cards.

> "Two honest caveats. One: this fixes *measurement and commitment integrity*, not
> physical transit speed — it removes promises that can never be met and stops
> penalties accruing against impossible targets. Two: getting to 90% and beyond still
> requires genuine transit-time reduction. So the sequence is: **make the promise
> achievable first, then make the promise tighter.**"

---

## SCENE 8 — The dashboard, briefly (8:20 – 9:10)

**ON SCREEN:** fast tour — click each tab for 6–8 seconds each.

> "The dashboard makes all of this operational. Six modules — performance overview,
> delay risk, shipping mode comparison, regional and market heatmaps with an
> interactive world map, customer segment impact, and a data explorer with CSV
> export. Every module responds to the filters on the left: shipping mode, region,
> market, customer segment, and country. One honest limitation — the source data has
> **no date column at all**, so a calendar date filter isn't possible without
> fabricating data; I provide a scheduled-commitment slider instead and documented
> that limitation in the paper."

---

## SCENE 9 — Close (9:10 – 9:45)

**ON SCREEN:** Research paper landing page, then GitHub repo.

> "So — a validated pipeline with zero data-quality contradictions, a diagnostic that
> identified the single dominant driver and *discarded* the six that didn't matter, a
> quantified 25-point improvement available immediately, and a dashboard that turns
> all of it into standing operational monitoring. The next phase would be prediction —
> and this analysis defined exactly why the existing `late_delivery_risk` field can't
> be used as a target for it, because it's a retrospective outcome, not a risk score.
> That's the correct place to stop and hand over. Thanks for watching."

---

## Post-production

| Step | Action |
|---|---|
| Trim | Cut the first 3s and last 3s of silence |
| Titles | Add a title card at 0:00: *Delivery Performance & Delay Risk Analysis — APL Logistics* |
| Captions | Enable YouTube auto-captions and correct any KPI mis-transcriptions |
| Chapters | Add timestamps from the scene list above into the description |
| Visibility | **Unlisted** (not Public, not Private) |
| Link | Copy `https://youtu.be/XXXXXXXXXXX` |

**Suggested description text:**

> Walkthrough of my internship project: Delivery Performance, Delay Risk, and Logistics
> Efficiency Analysis in Global Supply Chain Operations (APL Logistics / KWE Group).
> 180,519 order records · Streamlit dashboard · research paper · Python pipeline.
> Repo: https://github.com/skm-edu4/apl-logistics-delivery-performance-analysis

---

## Timing summary

| Scene | Topic | Time |
|---|---|---|
| 1 | Hook & title | 0:00 – 0:35 |
| 2 | What the project is | 0:35 – 1:20 |
| 3 | How it's built — pipeline | 1:20 – 3:10 |
| 4 | The core metric | 3:10 – 4:15 |
| 5 | Shipping mode comparison | 4:15 – 5:45 |
| 6 | Testing the obvious hypotheses | 5:45 – 7:15 |
| 7 | The quantified fix | 7:15 – 8:20 |
| 8 | Dashboard tour | 8:20 – 9:10 |
| 9 | Close | 9:10 – 9:45 |
