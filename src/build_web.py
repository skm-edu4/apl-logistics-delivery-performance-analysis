"""
APL Logistics — Web build
=========================
Renders the Markdown deliverables to standalone HTML under ``docs/`` so they
can be published with GitHub Pages, and copies the figures alongside them.

Run:  python src/build_web.py
"""

from __future__ import annotations

import re
import shutil
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
FIGURES = ROOT / "outputs" / "figures"
DOCS = ROOT / "docs"

# Live Streamlit deployment (Streamlit Community Cloud).
DASHBOARD_URL = "https://apl-logistics-delivery-performance-analysis-4ddfrk88uud2fclbp8.streamlit.app/"

CSS = """
:root{--ink:#1a2b3c;--muted:#5d6d7e;--line:#e3e8ee;--brand:#1f4e79;--bg:#f7f9fb;}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
 font:16px/1.65 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;}
.wrap{max-width:940px;margin:0 auto;padding:36px 22px 80px;background:#fff;
 min-height:100vh;box-shadow:0 0 30px rgba(0,0,0,.05);}
.topbar{background:var(--brand);color:#fff;padding:14px 22px;font-size:14px;}
.topbar a{color:#cfe3f7;margin-right:18px;text-decoration:none}
.topbar a:hover{text-decoration:underline}
h1{font-size:30px;line-height:1.25;margin:10px 0 6px;color:var(--ink)}
h2{font-size:23px;margin:38px 0 12px;padding-bottom:7px;border-bottom:2px solid var(--brand);
 color:var(--brand)}
h3{font-size:19px;margin:26px 0 9px;color:#2c5f8a}
h4{font-size:16px;margin:20px 0 8px;color:#3a3a3a}
p{margin:11px 0}
a{color:var(--brand)}
table{border-collapse:collapse;width:100%;margin:16px 0;font-size:14.5px;
 display:block;overflow-x:auto}
th{background:var(--brand);color:#fff;text-align:left;padding:9px 11px;
 font-weight:600;border:1px solid var(--brand)}
td{padding:8px 11px;border:1px solid var(--line);vertical-align:top}
tbody tr:nth-child(even){background:#eef3f8}
code{background:#f1f4f8;padding:1.5px 5px;border-radius:4px;
 font:13.5px/1.5 ui-monospace,SFMono-Regular,Menlo,monospace;color:#a03030}
pre{background:#1a2b3c;color:#e8eef4;padding:15px 17px;border-radius:8px;
 overflow-x:auto;font:13.5px/1.6 ui-monospace,SFMono-Regular,Menlo,monospace}
pre code{background:none;color:inherit;padding:0}
blockquote{margin:16px 0;padding:11px 18px;border-left:5px solid var(--brand);
 background:#f4f6f9;color:#2c3e50;border-radius:0 7px 7px 0}
img{max-width:100%;height:auto;display:block;margin:22px auto 6px;border-radius:7px;
 border:1px solid var(--line)}
em{color:#444}
hr{border:0;border-top:1px solid var(--line);margin:32px 0}
ul,ol{padding-left:26px}li{margin:5px 0}
.card{background:#fff;border:1px solid var(--line);border-left:5px solid var(--brand);
 border-radius:9px;padding:18px 22px;margin:16px 0}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(168px,1fr));gap:13px;margin:20px 0}
.kpi{background:#f7f9fb;border:1px solid var(--line);border-top:4px solid var(--brand);
 border-radius:8px;padding:13px 15px}
.kpi .v{font-size:25px;font-weight:700;color:var(--ink);line-height:1.15}
.kpi .l{font-size:12.5px;color:var(--muted);text-transform:uppercase;letter-spacing:.04em}
footer{margin-top:46px;padding-top:18px;border-top:1px solid var(--line);
 font-size:13.5px;color:var(--muted)}
"""

HEADER = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><style>{css}</style></head><body>
<div class="topbar"><b>APL Logistics — Delivery Performance, Delay Risk &amp; Logistics Efficiency</b>
&nbsp;·&nbsp; <a href="index.html">Home</a>
<a href="research_paper.html">Research Paper</a>
<a href="executive_summary.html">Executive Summary</a></div>
<div class="wrap">
"""

FOOTER = """
<footer>Delivery Performance, Delay Risk, and Logistics Efficiency Analysis in Global
Supply Chain Operations · APL Logistics (KWE Group) · Source dataset: 180,519 order
records · Delay gap = actual − scheduled shipping days</footer>
</div></body></html>
"""

KPI_BLOCK = """
<div class="kpis">
<div class="kpi"><div class="l">On-time rate</div><div class="v">42.71%</div></div>
<div class="kpi"><div class="l">Late risk ratio</div><div class="v">0.5729</div></div>
<div class="kpi"><div class="l">Avg delay</div><div class="v">+0.565 d</div></div>
<div class="kpi"><div class="l">Value at risk</div><div class="v">$18.08M</div></div>
<div class="kpi"><div class="l">Profit at risk</div><div class="v">$2.14M</div></div>
<div class="kpi"><div class="l">Mode effect (V)</div><div class="v">0.482</div></div>
</div>
"""


def render(md_path: Path, title: str, out_name: str) -> Path:
    text = md_path.read_text(encoding="utf-8")
    # figures move from ../outputs/figures/ to the local docs/figures/ folder
    text = re.sub(r"\.\./outputs/figures/([^)\s]+)", r"figures/\1", text)

    body = markdown.markdown(
        text,
        extensions=["tables", "fenced_code", "sane_lists", "attr_list"],
        output_format="html5",
    )
    html = HEADER.format(title=title, css=CSS) + body + FOOTER
    out = DOCS / out_name
    out.write_text(html, encoding="utf-8")
    print(f"Written: {out}  ({out.stat().st_size / 1024:.0f} KB)")
    return out


def landing(paper_url: str | None = None) -> None:
    cards = [
        ("📄 Research Paper", "research_paper.html",
         "Full EDA, statistical testing, effect-size diagnosis, limitations and "
         "prioritised recommendations. 15 figures, 17 tables."),
        ("📋 Executive Summary", "executive_summary.html",
         "Plain-language briefing for government and policy stakeholders: findings, "
         "policy relevance and recommended actions."),
    ]
    card_html = "".join(
        f'<div class="card"><h3 style="margin-top:0"><a href="{href}">{name}</a></h3>'
        f"<p>{desc}</p></div>"
        for name, href, desc in cards
    )
    dash = ""
    if DASHBOARD_URL:
        dash = (
            '<div class="card"><h3 style="margin-top:0">🚀 Live dashboard</h3>'
            "<p>The full analytics application — six interactive modules with filters "
            "for shipping mode, region, market, customer segment and country, plus "
            "CSV downloads.</p>"
            f'<p><a href="{DASHBOARD_URL}" target="_blank" rel="noopener" '
            'style="display:inline-block;background:#1f4e79;color:#fff;padding:11px 22px;'
            'border-radius:7px;text-decoration:none;font-weight:600">'
            "Open the Streamlit dashboard →</a></p></div>"
        )

    html = HEADER.format(title="APL Logistics — Delivery Performance Analysis", css=CSS)
    html += """
<h1>Delivery Performance, Delay Risk, and Logistics Efficiency Analysis
in Global Supply Chain Operations</h1>
<p><b>Case organisation:</b> APL Logistics (KWE Group) &nbsp;·&nbsp;
<b>Dataset:</b> 180,519 order records, 164 countries, 23 order regions,
5 global markets, 4 shipping modes &nbsp;·&nbsp;
<b>Analytical base:</b> 172,765 delivered orders</p>
""" + KPI_BLOCK + dash + "<h2>What this project contains</h2>" + card_html + """
<div class="card"><h3 style="margin-top:0">🔎 Headline finding</h3>
<p><b>Delay is a shipping-mode and promise-calibration problem — not a geography,
customer or product problem.</b> Shipping mode alone carries a <i>large</i> effect size
(Cramér's V = 0.482), while region (0.021), market (0.007, n.s.), payment type
(0.006, n.s.), product category (0.016, n.s.) and customer segment (0.004, n.s.)
are negligible. <i>First Class</i> promises 1 day but always takes exactly 2 days
(100% structurally late); <i>Second Class</i> promises 2 days but takes 3.993 days —
the same transit time as <i>Standard Class</i>. Recalibrating the promise table lifts
measured on-time performance from <b>42.71% → 68.46% (+25.75 pp)</b> at configuration
cost only.</p></div>

<h2>Methodology at a glance</h2>
<p>Deliveries are classified with a signed delay gap
(<code>actual shipping days − scheduled shipping days</code>): positive = delayed,
zero = on-time, negative = early. Five KPIs are tracked — on-time delivery rate,
average delivery delay, late delivery risk ratio, shipping mode efficiency index and
regional delay index. Drivers are tested with chi-square tests, <b>Cramér's V</b>
effect sizes, one-way ANOVA and a deterministic promise-recalibration simulation.</p>

<h2>Dashboard modules</h2>
<ul>
<li><b>📊 Delivery Performance Overview</b> — KPI cards, status composition, delay-gap distribution</li>
<li><b>⚠️ Delay Risk Analysis</b> — <code>late_delivery_risk</code> split, gap histograms, risk-driver ranking</li>
<li><b>🚚 Shipping Mode Comparison</b> — mode-wise delay, efficiency index, SLA compliance</li>
<li><b>🌍 Regional &amp; Market Heatmaps</b> — region × market heatmap, world choropleth, market efficiency</li>
<li><b>👥 Customer Segment Impact</b> — segment scorecards, SLA exposure, profit at risk</li>
<li><b>🗂️ Data Explorer</b> — aggregated or raw records with CSV download</li>
</ul>

<h2>Links</h2>
<ul>
<li><b>Live dashboard:</b> <a href="https://apl-logistics-delivery-performance-analysis-4ddfrk88uud2fclbp8.streamlit.app/">apl-logistics-delivery-performance-analysis-4ddfrk88uud2fclbp8.streamlit.app</a></li>
<li><b>Source code:</b> <a href="https://github.com/skm-edu4/apl-logistics-delivery-performance-analysis">github.com/skm-edu4/apl-logistics-delivery-performance-analysis</a></li>
<li><b>Research paper (Word):</b> <a href="research_paper.docx">download .docx</a></li>
<li><b>Executive summary (Word):</b> <a href="executive_summary.docx">download .docx</a></li>
</ul>
"""
    html += FOOTER
    out = DOCS / "index.html"
    out.write_text(html, encoding="utf-8")
    print(f"Written: {out}  ({out.stat().st_size / 1024:.0f} KB)")


def main() -> None:
    DOCS.mkdir(parents=True, exist_ok=True)

    # figures
    dest = DOCS / "figures"
    dest.mkdir(exist_ok=True)
    for f in sorted(FIGURES.glob("*.png")):
        shutil.copy2(f, dest / f.name)
    print(f"Copied {len(list(dest.glob('*.png')))} figures -> {dest}")

    render(REPORTS / "research_paper.md",
           "Research Paper — Delivery Performance, Delay Risk & Logistics Efficiency",
           "research_paper.html")
    render(REPORTS / "executive_summary.md",
           "Executive Summary — Delivery Performance, Delay Risk & Logistics Efficiency",
           "executive_summary.html")
    landing()

    # downloadable Word versions on the Pages site
    for name in ("research_paper.docx", "executive_summary.docx"):
        src = REPORTS / name
        if src.exists():
            shutil.copy2(src, DOCS / name)
            print(f"Copied {name} -> docs/")


if __name__ == "__main__":
    main()
