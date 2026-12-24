# Video Script 2 — Internship Experience & Feedback Video

**Purpose:** Share your internship experience, learnings and feedback.
**Target length:** 5–7 minutes
**Recording tool:** QuickTime (File → New Screen Recording) or camera on a phone
**Upload:** YouTube → **Unlisted** → copy the `https://youtu.be/...` link

> ⚠️ **Everything in `[SQUARE BRACKETS]` is a placeholder you must replace with your own
> facts.** I have written the structure, the flow and the full spoken text around them —
> but I don't know your program dates, mentor, or personal experience, and I won't
> invent them. Fill the brackets in, read it aloud twice, then record.

---

## Placeholder inventory — fill these in first

| # | Placeholder | Where it appears |
|---|---|---|
| 1 | `[PROGRAM NAME]` — e.g. Unified Mentor | Scene 1, 7 |
| 2 | `[COMPANY / CASE ORG]` — APL Logistics (KWE Group) | Scene 1 |
| 3 | `[START MONTH] – [END MONTH YEAR]` and `[WEEKS]` weeks | Scene 1 |
| 4 | `[MENTOR NAME]` | Scene 6 |
| 5 | `[YOUR COLLEGE / DEGREE / YEAR]` | Scene 1 |
| 6 | `[YOUR PRIOR SKILL LEVEL]` — honest baseline before starting | Scene 3 |
| 7 | `[ONE REAL STRUGGLE]` — a genuine difficulty you hit | Scene 4 |
| 8 | `[ONE THING THE PROGRAM DID WELL]` | Scene 6 |
| 9 | `[ONE SUGGESTED IMPROVEMENT]` | Scene 6 |
| 10 | `[NUMBER OF PROJECTS / TASKS]` and `[ANY MILESTONE]` | Scene 2 |

---

## SCENE 1 — Introduction (0:00 – 0:50)

**ON SCREEN:** You to camera, or a simple title card with your name.

> "Hi, I'm `[YOUR NAME]`. I'm `[YOUR COLLEGE / DEGREE / YEAR]`, and I just completed
> a `[WEEKS]`-week internship with `[PROGRAM NAME]`, working on a data analytics project
> for `[COMPANY / CASE ORG]` — a global logistics organisation in the KWE Group.
> The project was *Delivery Performance, Delay Risk and Logistics Efficiency Analysis
> in Global Supply Chain Operations*. In this video I'll share what the experience was
> like, what I actually learned, and my honest feedback on the program."

---

## SCENE 2 — What the internship involved (0:50 – 2:00)

**ON SCREEN:** Optional — the GitHub repo or dashboard in the background, your voice over.

> "The brief was to take a raw operational dataset — 180,519 order records across 164
> countries — and turn it into something a logistics team could actually act on.
> `[MILESTONE: e.g. I delivered a cleaning pipeline, a full statistical analysis,
> a Streamlit dashboard, and a research paper in N weeks]`"

> "A typical week looked like: understanding the requirements and the data on Monday,
> building and validating the analysis mid-week, then reviewing results with
> `[MENTOR NAME]` and fixing what didn't hold up. I delivered
> `[NUMBER OF PROJECTS / TASKS]` work items over the internship."

**Be specific here** — name 2–3 things you personally did:
- cleaned a Latin-1 encoded file and standardised geography across 164 countries
- computed KPIs and validated them against the source fields
- built an interactive dashboard with six modules and five filters
- wrote a research paper with statistical testing and effect sizes

---

## SCENE 3 — Where I started and what I learned (2:00 – 3:30)

> "Before this, my honest baseline was `[YOUR PRIOR SKILL LEVEL]` — I could
> `[e.g. write Python loops and use pandas for simple filtering]`, but I had never
> done a full end-to-end analysis on data this size, and I had never deployed
> anything for other people to use."

> "Three things really clicked for me."

> "**First, data quality is most of the job.** I spent a large share of my time on
> cleaning — encoding, standardising region and country names, handling missing
> values, quarantining cancelled orders — and then *validating* it: proving there were
> zero contradictions between the delivery status, the computed delay gap and the risk
> flag. I used to think cleaning was the boring part before the real analysis. Now I
> think it *is* the real analysis, because every number you publish rests on it."

> "**Second, statistical significance is not the same as importance.** With 172,000
> records, almost everything looked significant. Learning to report effect sizes —
> Cramér's V — rather than just p-values changed how I read results. It stopped me
> recommending that the team fix their regions, when the real answer was the shipping
> mode."

> "**Third, shipping code changes how you think.** Having to make a dashboard that
> someone else could actually use forced me to document assumptions, handle empty
> states, and be honest about limitations — like the fact that the dataset had no date
> column, so I couldn't build a date filter and had to say so instead of faking one."

---

## SCENE 4 — The hardest part (3:30 – 4:40)

> "The hardest part was `[ONE REAL STRUGGLE]`."

**Use one of these if you need a starting point, then add your own detail:**

- *"…getting the encoded file to parse correctly. It threw a UnicodeDecodeError and
  I spent a while assuming the file was corrupt, before realising it was Latin-1 and
  that Spanish place names were being misread. The lesson was to check the encoding
  before assuming the data is broken."*

- *"…deciding what to do with cancelled orders. Including them made the on-time rate
  look different, and excluding them without justification would have been dishonest.
  I ended up quarantining them and documenting the decision — and learned that
  analytical choices have to be defensible, not just convenient."*

- *"…knowing when a result was actually meaningful. Early on I reported differences
  that looked impressive but were noise. My mentor pushed me to quantify the effect
  size, and that's when the analysis became credible."*

> "What I took away from it: when something isn't working, **go back to the
> assumptions before you go back to the code.**"

---

## SCENE 5 — What surprised me (4:40 – 5:20)

> "Something that genuinely surprised me: the biggest finding in the project was a
> *negative* result. I expected the delay to be concentrated in difficult regions —
> Africa, South Asia, long lanes. The data said otherwise. Geography explained almost
> nothing; the shipping mode explained almost everything. Being willing to say
> *"the obvious answer isn't supported by the evidence"* was the most valuable thing
> the analysis produced — and it's a muscle I didn't have before this internship."

---

## SCENE 6 — Feedback on the program (5:20 – 6:20)

> "On feedback for `[PROGRAM NAME]`."

> "**What worked well:** `[ONE THING THE PROGRAM DID WELL]` — for me, that was
> `[e.g. the project brief was detailed and realistic, so I spent my time analysing
> rather than guessing what was expected]`, and `[MENTOR NAME]` gave specific,
> actionable review rather than vague direction."

> "**One suggestion:** `[ONE SUGGESTED IMPROVEMENT]` — for example,
> `[e.g. an earlier checkpoint on data validation would have saved me a week]` or
> `[e.g. a short session on communicating results, not just producing them]`."

> "Overall, the internship gave me something a course can't: a real dataset, a real
> deadline, and a real standard of proof. I'd recommend it to anyone who wants to move
> from *knowing the tools* to *knowing when the answer is trustworthy*."

---

## SCENE 7 — Advice + close (6:20 – 7:00)

> "For anyone starting the same program: **read the data before you write the code.**
> Spend the first two days just understanding every field, checking the encoding,
> counting the missing values and proving the relationships between columns. Every
> good finding I had came from that, and every mistake I made came from skipping it."

> "Thanks for watching — the full project, dashboard and research paper are linked
> below."

---

## Post-production

| Step | Action |
|---|---|
| Trim | Cut first/last 3s of silence |
| Title card | `[YOUR NAME] — Internship Experience & Feedback` |
| Captions | Enable auto-captions; fix names and program name |
| Description | Add links to repo + paper + dashboard |
| Visibility | **Unlisted** |
| Link | Copy `https://youtu.be/XXXXXXXXXXX` |

**Suggested description text:**

> My internship experience and feedback — [PROGRAM NAME], working on a Delivery
> Performance & Delay Risk analysis for a global logistics operation. What I learned,
> what was hardest, and my honest feedback on the program.
> Project repo: https://github.com/skm-edu4/apl-logistics-delivery-performance-analysis

---

## Timing summary

| Scene | Topic | Time |
|---|---|---|
| 1 | Introduction | 0:00 – 0:50 |
| 2 | What the internship involved | 0:50 – 2:00 |
| 3 | Where I started & what I learned | 2:00 – 3:30 |
| 4 | The hardest part | 3:30 – 4:40 |
| 5 | What surprised me | 4:40 – 5:20 |
| 6 | Feedback on the program | 5:20 – 6:20 |
| 7 | Advice + close | 6:20 – 7:00 |
