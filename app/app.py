"""
APL Logistics — Delivery Performance, Delay Risk & Logistics Efficiency
======================================================================
Streamlit dashboard.

Run:  streamlit run app/app.py
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

def _find_project_root() -> Path:
    """Locate the folder that holds data/ and outputs/.

    Works whether this file sits at the repository root (Streamlit Community
    Cloud runs the root ``app.py`` shim) or inside app/ (local checkout).
    """
    here = Path(__file__).resolve().parent
    for candidate in (here, *here.parents):
        if (candidate / "data").is_dir() and (candidate / "outputs").is_dir():
            return candidate
    return here


ROOT = _find_project_root()
DATA = ROOT / "data" / "apl_logistics_clean.csv"
KPI_JSON = ROOT / "outputs" / "kpis.json"

st.set_page_config(
    page_title="APL Logistics | Delivery Performance & Delay Risk",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

BRAND = dict(late="#d64545", ok="#2e8b57", early="#3b7dd8", neutral="#7f8c8d",
             accent="#8e44ad", dark="#2c3e50")
C = ["#3b7dd8", "#2e8b57", "#d64545", "#f39c12", "#8e44ad", "#16a085",
     "#c0392b", "#2980b9", "#27ae60", "#d35400"]


# --------------------------------------------------------------------------
# styling
# --------------------------------------------------------------------------
st.markdown(
    """
    <style>
      .block-container {padding-top: 1.4rem; max-width: 1400px;}
      h1, h2, h3 {font-family: 'Source Sans Pro', sans-serif;}
      div[data-testid="stMetricValue"] {font-size: 2.0rem; font-weight: 700;}
      div[data-testid="stMetricLabel"] {font-size: .92rem; color:#555;}
      .kpi-card {
          background: #f7f9fb; border: 1px solid #e3e8ee; border-left: 5px solid #3b7dd8;
          border-radius: 8px; padding: 14px 18px; height: 100%;
      }
      .kpi-card h4 {margin:0 0 4px 0; font-size:.85rem; color:#5d6d7e; font-weight:600;
                    text-transform:uppercase; letter-spacing:.04em;}
      .kpi-card .val {font-size:1.9rem; font-weight:700; color:#1a2b3c; line-height:1.1;}
      .kpi-card .sub {font-size:.8rem; color:#7f8c8d; margin-top:3px;}
      .alert {background:#fdf0f0; border-left:5px solid #d64545; padding:10px 14px;
              border-radius:6px; font-size:.9rem; margin-bottom:6px;}
      .good  {background:#effaf3; border-left:5px solid #2e8b57; padding:10px 14px;
              border-radius:6px; font-size:.9rem; margin-bottom:6px;}
      .note  {background:#f4f6f9; border-left:5px solid #7f8c8d; padding:10px 14px;
              border-radius:6px; font-size:.85rem; color:#5d6d7e;}
      div[data-testid="stExpander"] {background:#fbfcfe; border:1px solid #e8edf2;
                                     border-radius:8px;}
    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------------------------------
# data loading / filtering
# --------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def load_data() -> pd.DataFrame:
    # The uncompressed CSV is produced locally by src/clean.py; the repository
    # ships the gzip copy so the deployed app works without the raw source.
    for path in (DATA, DATA.with_suffix(DATA.suffix + ".gz")):
        if path.exists():
            df = pd.read_csv(path, encoding="utf-8")
            break
    else:
        raise FileNotFoundError(
            "Cleaned dataset not found. Run `python src/clean.py` first."
        )
    df["Delivery Class"] = pd.Categorical(
        df["Delivery Class"], categories=["Early", "On-time", "Delayed"], ordered=True
    )
    return df


@st.cache_data(show_spinner=False)
def load_kpis() -> dict:
    import json

    return json.loads(KPI_JSON.read_text(encoding="utf-8"))


df_all = load_data()
K = load_kpis()

# Cancelled orders never reached the customer — they are excluded from all
# service-level metrics and reported separately in the overview.
df = df_all[df_all["Delivery Status"] != "Canceled"].copy()

with st.sidebar:
    st.markdown("## 🎛️ Filters")
    st.caption("All modules below respond to these controls.")

    modes = sorted(df["Shipping Mode"].unique())
    sel_modes = st.multiselect("Shipping mode", modes, default=modes)

    regions = sorted(df["Order Region"].unique())
    sel_regions = st.multiselect("Order region", regions, default=regions)

    markets = sorted(df["Market"].unique())
    sel_markets = st.multiselect("Market", markets, default=markets)

    segments = sorted(df["Customer Segment"].unique())
    sel_segments = st.multiselect("Customer segment", segments, default=segments)

    countries = sorted(df["Order Country"].unique())
    sel_countries = st.multiselect("Order country", countries)

    promise_days = sorted(df["Days for shipment (scheduled)"].unique())
    sel_promise = st.slider(
        "Scheduled delivery commitment (days)", 0, 4, (0, 4),
        help="The source dataset contains no calendar date field, so a date-range "
             "filter cannot be applied. The scheduled commitment window is used as "
             "the temporal proxy.",
    )

    st.divider()
    if st.button("↺  Reset all filters", width="stretch"):
        st.cache_data.clear()
        st.rerun()

    st.markdown(
        '<div class="note">📅 <b>Date range selector:</b> not available — the '
        'source extract has no order-date column. Use the scheduled-commitment '
        'slider above instead.</div>',
        unsafe_allow_html=True,
    )

    st.divider()
    st.markdown("### 🔗 Project links")
    st.markdown(
        "- [📄 Research paper]"
        "(https://skm-edu4.github.io/apl-logistics-delivery-performance-analysis/"
        "research_paper.html)\n"
        "- [📋 Executive summary]"
        "(https://skm-edu4.github.io/apl-logistics-delivery-performance-analysis/"
        "executive_summary.html)\n"
        "- [💻 GitHub repository]"
        "(https://github.com/skm-edu4/apl-logistics-delivery-performance-analysis)"
    )
    st.caption(
        "APL Logistics (KWE Group) · 180,519 order records · "
        "172,765 delivered orders analysed"
    )

# ---------------------------------------------------------------- apply filters
d = df[
    df["Shipping Mode"].isin(sel_modes)
    & df["Order Region"].isin(sel_regions)
    & df["Market"].isin(sel_markets)
    & df["Customer Segment"].isin(sel_segments)
    & df["Days for shipment (scheduled)"].between(*sel_promise)
]
if sel_countries:
    d = d[d["Order Country"].isin(sel_countries)]

if d.empty:
    st.warning("No records match the current filter combination.")
    st.stop()


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def kpi_card(label: str, value: str, sub: str, color: str = "#3b7dd8") -> str:
    return (
        f'<div class="kpi-card" style="border-left-color:{color}">'
        f'<h4>{label}</h4><div class="val">{value}</div>'
        f'<div class="sub">{sub}</div></div>'
    )


def subset_kpis(x: pd.DataFrame) -> dict:
    n = len(x)
    if n == 0:
        return {}
    late = x["Delivery Delay Gap"] > 0
    return {
        "orders": n,
        "on_time": x["On Time"].mean() * 100,
        "late": late.mean() * 100,
        "avg_gap": x["Delivery Delay Gap"].mean(),
        "avg_late": x.loc[late, "Delivery Delay Gap"].mean() if late.any() else 0.0,
        "risk": x["Late_delivery_risk"].mean() * 100,
        "value": x["Order Item Total"].sum(),
        "profit": x["Order Profit Per Order"].sum(),
        "profit_risk": x.loc[late, "Order Profit Per Order"].sum(),
    }


def group_risk(x: pd.DataFrame, col: str) -> pd.DataFrame:
    g = x.groupby(col, observed=True).agg(
        Orders=("On Time", "size"),
        **{"On-Time Rate (%)": ("On Time", "mean")},
        **{"Late Risk (%)": ("Late_delivery_risk", "mean")},
        **{"Avg Delay Gap (days)": ("Delivery Delay Gap", "mean")},
    ).reset_index()
    g["On-Time Rate (%)"] = (g["On-Time Rate (%)"] * 100).round(2)
    g["Late Risk (%)"] = (g["Late Risk (%)"] * 100).round(2)
    g["Avg Delay Gap (days)"] = g["Avg Delay Gap (days)"].round(3)
    # Delay index relative to the current selection (100 = selection average)
    g["Delay Index"] = (g["Late Risk (%)"] / (x["Late_delivery_risk"].mean() * 100) * 100).round(1)
    return g


S = subset_kpis(d)


# --------------------------------------------------------------------------
# header
# --------------------------------------------------------------------------
st.markdown(
    "<h1 style='margin-bottom:0'>📦 APL Logistics — Delivery Performance, "
    "Delay Risk & Logistics Efficiency</h1>",
    unsafe_allow_html=True,
)
st.caption(
    f"Diagnostic analytics over **{S['orders']:,}** delivered orders "
    f"(of {K['orders_total']:,} records; {K['orders_canceled']:,} cancelled excluded)  •  "
    f"164 countries  •  23 order regions  •  5 markets  •  4 shipping modes"
)

tab_ov, tab_risk, tab_mode, tab_geo, tab_seg, tab_data = st.tabs([
    "📊  Delivery Performance Overview",
    "⚠️  Delay Risk Analysis",
    "🚚  Shipping Mode Comparison",
    "🌍  Regional & Market Heatmaps",
    "👥  Customer Segment Impact",
    "🗂️  Data Explorer",
])


# ==========================================================================
# TAB 1 — DELIVERY PERFORMANCE OVERVIEW
# ==========================================================================
with tab_ov:
    st.subheader("Delivery performance overview")

    delta_orders = f"{S['orders']:,} orders in scope"
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        st.markdown(
            kpi_card("On-time delivery rate", f"{S['on_time']:.1f}%",
                     f"{S['on_time']-K['on_time_delivery_rate_pct']:+.1f} pp vs network",
                     BRAND["ok"]),
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            kpi_card("Late delivery risk", f"{S['late']:.1f}%",
                     f"ratio {S['risk']/100:.3f}", BRAND["late"]),
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            kpi_card("Avg delivery delay", f"{S['avg_gap']:.2f} d",
                     "actual − scheduled, all orders", "#f39c12"),
            unsafe_allow_html=True,
        )
    with c4:
        st.markdown(
            kpi_card("Avg delay (late only)", f"{S['avg_late']:.2f} d",
                     "excess days when late", BRAND["accent"]),
            unsafe_allow_html=True,
        )
    with c5:
        st.markdown(
            kpi_card("Order value at risk", f"${S['profit_risk']:,.0f}",
                     "profit on delayed orders", BRAND["dark"]),
            unsafe_allow_html=True,
        )

    st.markdown(f'<div class="note">🔎 Scope: {delta_orders}. '
                f'Network baseline — on-time {K["on_time_delivery_rate_pct"]:.1f}%, '
                f'late {K["late_delivery_rate_pct"]:.1f}%, '
                f'avg delay {K["average_delivery_delay_days"]:.3f} days.</div>',
                unsafe_allow_html=True)

    st.divider()

    # --- status composition + delay gap
    left, right = st.columns(2)

    with left:
        st.markdown("#### Delivery status mix")
        sc = d["Delivery Status"].value_counts()
        fig = px.pie(
            names=sc.index, values=sc.values, hole=0.55,
            color=sc.index,
            color_discrete_map={
                "Late delivery": BRAND["late"], "On time": BRAND["ok"],
                "Early delivery": BRAND["early"],
            },
        )
        fig.update_traces(textposition="inside", textinfo="percent+label",
                          hovertemplate="%{label}<br>%{value:,} orders<extra></extra>")
        fig.update_layout(height=330, margin=dict(t=10, b=10, l=10, r=10),
                          showlegend=False,
                          annotations=[dict(text=f"{S['orders']:,}<br>orders",
                                            showarrow=False, font_size=13)])
        st.plotly_chart(fig, width="stretch")

    with right:
        st.markdown("#### Delivery delay gap distribution")
        vc = d["Delivery Delay Gap"].value_counts().sort_index()
        fig = px.bar(
            x=vc.index.astype(str), y=vc.values,
            labels={"x": "Delay gap (days)", "y": "Orders"},
            color=vc.index, color_discrete_map={g: (BRAND["early"] if g < 0
                                                 else BRAND["ok"] if g == 0
                                                 else BRAND["late"]) for g in vc.index},
        )
        fig.update_traces(hovertemplate="Gap %{x} d<br>%{y:,} orders<extra></extra>")
        fig.update_layout(height=330, showlegend=False,
                          margin=dict(t=10, b=40, l=10, r=10),
                          coloraxis_showscale=False)
        st.plotly_chart(fig, width="stretch")

    # --- scorecards
    st.markdown("#### Performance scorecards")
    sc1, sc2 = st.columns(2)

    with sc1:
        g = group_risk(d, "Delivery Class")
        fig = px.bar(g, x="Delivery Class", y="Orders", color="Delivery Class",
                     color_discrete_map={"Early": BRAND["early"],
                                         "On-time": BRAND["ok"],
                                         "Delayed": BRAND["late"]},
                     text="Orders")
        fig.update_traces(texttemplate="%{text:,}", textposition="outside")
        fig.update_layout(height=300, showlegend=False,
                          margin=dict(t=20, b=10, l=10, r=10),
                          annotations=[dict(
                              text=(f"On-time (gap ≤ 0): {S['on_time']:.1f}%  •  "
                                    f"Early: {d['Delivery Class'].eq('Early').mean()*100:.1f}%  •  "
                                    f"Delayed: {S['late']:.1f}%"),
                              xref="paper", yref="paper", x=0, y=1.14,
                              showarrow=False, font_size=12)])
        st.plotly_chart(fig, width="stretch")

    with sc2:
        promise = group_risk(d, "Days for shipment (scheduled)").rename(
            columns={"Days for shipment (scheduled)": "Scheduled days"})
        fig = px.line(promise, x="Scheduled days", y="Late Risk (%)",
                      markers=True, text="Late Risk (%)")
        fig.update_traces(texttemplate="%{text:.1f}%", textposition="top center",
                          line_color=BRAND["late"], marker_size=11)
        fig.add_hline(y=S["late"], line_dash="dot", line_color=BRAND["neutral"],
                      annotation_text=f"selection avg {S['late']:.1f}%",
                      annotation_font_size=11)
        fig.update_layout(height=300, margin=dict(t=30, b=10, l=10, r=10),
                          yaxis_range=[0, min(115, promise["Late Risk (%)"].max() * 1.35)])
        st.plotly_chart(fig, width="stretch")

    st.markdown(
        '<div class="note">📌 <b>Delay gap</b> = actual shipping days − scheduled '
        'shipping days. Positive = late, zero = on time, negative = early. '
        'Cancelled orders are excluded because they never reached the customer.</div>',
        unsafe_allow_html=True,
    )


# ==========================================================================
# TAB 2 — DELIVERY RISK ANALYSIS
# ==========================================================================
with tab_risk:
    st.subheader("Delay risk analysis")

    r1, r2, r3, r4 = st.columns(4)
    r1.metric("Late_delivery_risk = 1", f"{int((d['Late_delivery_risk']==1).sum()):,}",
              f"{S['late']:.2f}% of selection")
    r2.metric("Late_delivery_risk = 0", f"{int((d['Late_delivery_risk']==0).sum()):,}",
              f"{100-S['late']:.2f}% of selection")
    r3.metric("Mean delay gap", f"{S['avg_gap']:.3f} d",
              f"median {d['Delivery Delay Gap'].median():.0f} d")
    r4.metric("Max delay gap", f"{int(d['Delivery Delay Gap'].max())} d",
              f"p90 {np.percentile(d['Delivery Delay Gap'], 90):.0f} d")

    st.divider()

    left, right = st.columns(2)

    with left:
        st.markdown("#### Late delivery risk distribution")
        fig = px.histogram(
            d, x="Delivery Delay Gap", color="Delivery Status", barmode="group",
            color_discrete_map={"Late delivery": BRAND["late"],
                                "On time": BRAND["ok"],
                                "Early delivery": BRAND["early"]},
            category_orders={"Delivery Delay Gap": sorted(d["Delivery Delay Gap"].unique())},
        )
        fig.update_layout(height=360, bargap=0.15,
                          margin=dict(t=10, b=40, l=10, r=10),
                          xaxis_title="Delay gap (days)", yaxis_title="Orders",
                          legend_title="")
        st.plotly_chart(fig, width="stretch")

    with right:
        st.markdown("#### Risk drivers — categorical late risk (%)")
        driver = st.selectbox(
            "Analyse late risk by", ["Order Region", "Market", "Order Country",
                                     "Category Name", "Department Name",
                                     "Order Status", "Type (payment)",
                                     "Shipping Mode", "Customer Segment"],
            label_visibility="collapsed",
        )
        col = {"Type (payment)": "Type"}.get(driver, driver)
        g = group_risk(d, col).sort_values("Late Risk (%)")
        top = g.tail(15) if len(g) > 15 else g
        fig = px.bar(top, x="Late Risk (%)", y=col, orientation="h",
                     color="Late Risk (%)", color_continuous_scale="RdYlGn_r",
                     text="Late Risk (%)", hover_data=["Orders", "Avg Delay Gap (days)"])
        fig.add_vline(x=S["late"], line_dash="dot", line_color="black",
                      annotation_text="selection avg",
                      annotation_font_size=10)
        fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        fig.update_layout(height=360, coloraxis_showscale=False,
                          margin=dict(t=10, b=10, l=10, r=60), showlegend=False)
        st.plotly_chart(fig, width="stretch")

    # Delay gap by order status / payment type
    st.markdown("#### Delay gap by order stage and payment type")
    a, b = st.columns(2)
    with a:
        g = group_risk(d, "Order Status").sort_values("Avg Delay Gap (days)")
        fig = px.bar(g, x="Avg Delay Gap (days)", y="Order Status", orientation="h",
                     color="Late Risk (%)", color_continuous_scale="RdYlGn_r",
                     text="Avg Delay Gap (days)", hover_data=["Orders"])
        fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")
        fig.update_layout(height=340, coloraxis_showscale=False,
                          margin=dict(t=10, b=10, l=10, r=60), showlegend=False)
        st.plotly_chart(fig, width="stretch")
    with b:
        g = group_risk(d, "Type").sort_values("Avg Delay Gap (days)")
        fig = px.bar(g, x="Avg Delay Gap (days)", y="Type", orientation="h",
                     color="Late Risk (%)", color_continuous_scale="RdYlGn_r",
                     text="Avg Delay Gap (days)", hover_data=["Orders"])
        fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")
        fig.update_layout(height=340, coloraxis_showscale=False,
                          margin=dict(t=10, b=10, l=10, r=60), showlegend=False)
        st.plotly_chart(fig, width="stretch")

    st.markdown(
        f'<div class="alert">⚠️ <b>{S["late"]:.1f}%</b> of the selected shipments are '
        f'flagged late, carrying <b>${S["profit_risk"]:,.0f}</b> of order profit. '
        f'The single strongest predictor in the data is <b>shipping mode</b> '
        f'(χ² p &lt; 0.001).</div>',
        unsafe_allow_html=True,
    )


# ==========================================================================
# TAB 3 — SHIPPING MODE COMPARISON
# ==========================================================================
with tab_mode:
    st.subheader("Shipping mode comparison & SLA compliance")

    g = group_risk(d, "Shipping Mode")
    g["Scheduled d"] = g["Shipping Mode"].map(
        d.groupby("Shipping Mode")["Days for shipment (scheduled)"].mean().round(2))
    g["Actual d"] = g["Shipping Mode"].map(
        d.groupby("Shipping Mode")["Days for shipping (real)"].mean().round(2))

    worst = g["Avg Delay Gap (days)"].max()
    best = g["Avg Delay Gap (days)"].min()
    span = max(worst - best, 1e-9)
    g["Efficiency Index"] = (
        0.5 * g["On-Time Rate (%)"] + 0.5 * (1 - (g["Avg Delay Gap (days)"] - best) / span) * 100
    ).round(1)
    g = g.sort_values("Efficiency Index", ascending=False)

    st.dataframe(
        g[["Shipping Mode", "Orders", "On-Time Rate (%)", "Late Risk (%)",
           "Avg Delay Gap (days)", "Scheduled d", "Actual d", "Delay Index",
           "Efficiency Index"]].reset_index(drop=True),
        width="stretch", hide_index=True,
    )

    st.caption(
        "**Shipping Mode Efficiency Index** = 0.5 × on-time rate + 0.5 × (1 − normalised "
        "mean delay gap), scaled 0–100. **Delay Index** = mode late risk ÷ selection "
        "late risk × 100 (100 = average)."
    )

    st.divider()
    left, right = st.columns(2)

    with left:
        st.markdown("#### Scheduled vs actual shipping time")
        fig = go.Figure()
        fig.add_bar(name="Scheduled (days)", x=g["Shipping Mode"], y=g["Scheduled d"],
                    marker_color="#95a5a6")
        fig.add_bar(name="Actual (days)", x=g["Shipping Mode"], y=g["Actual d"],
                    marker_color=BRAND["dark"])
        for i, r in g.iterrows():
            fig.add_annotation(x=r["Shipping Mode"], y=r["Actual d"],
                               text=f"{r['Avg Delay Gap (days)']:+.2f} d",
                               showarrow=False, yshift=13,
                               font_color=BRAND["late"], font_size=12)
        fig.update_layout(barmode="group", height=360, legend_orientation="h",
                          legend_y=1.12, margin=dict(t=30, b=40, l=10, r=10),
                          yaxis_title="Days")
        st.plotly_chart(fig, width="stretch")

    with right:
        st.markdown("#### SLA compliance by mode")
        gs = g.sort_values("On-Time Rate (%)")
        fig = px.bar(gs, x="On-Time Rate (%)", y="Shipping Mode", orientation="h",
                     color="Efficiency Index", color_continuous_scale="YlGn",
                     text="On-Time Rate (%)",
                     hover_data=["Orders", "Late Risk (%)", "Avg Delay Gap (days)"])
        fig.add_vline(x=S["on_time"], line_dash="dot", line_color="black",
                      annotation_text=f"selection avg {S['on_time']:.1f}%",
                      annotation_font_size=10)
        fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        fig.update_layout(height=360, coloraxis_showscale=False,
                          margin=dict(t=10, b=10, l=10, r=60), showlegend=False)
        st.plotly_chart(fig, width="stretch")

    # stacked outcome mix
    st.markdown("#### Delivery outcome mix by shipping mode")
    ct = pd.crosstab(d["Shipping Mode"], d["Delivery Status"], normalize="index") * 100
    for c_ in ["On time", "Early delivery", "Late delivery"]:
        if c_ not in ct:
            ct[c_] = 0.0
    ct = ct[["On time", "Early delivery", "Late delivery"]].reset_index().melt(
        id_vars="Shipping Mode", var_name="Delivery Status", value_name="Share")

    fig = px.bar(ct, x="Shipping Mode", y="Share", color="Delivery Status",
                 color_discrete_map={"Late delivery": BRAND["late"],
                                     "On time": BRAND["ok"],
                                     "Early delivery": BRAND["early"]},
                 text="Share")
    fig.update_traces(texttemplate="%{text:.0f}%", textposition="inside")
    fig.update_layout(height=340, barmode="stack", legend_orientation="h",
                      legend_y=1.12, margin=dict(t=30, b=10, l=10, r=10),
                      yaxis_title="% of shipments in mode")
    st.plotly_chart(fig, width="stretch")

    worst_row = g.iloc[-1]
    best_row = g.iloc[0]
    st.markdown(
        f'<div class="alert">⚠️ <b>{worst_row["Shipping Mode"]}</b> is the weakest mode: '
        f'{worst_row["Late Risk (%)"]:.1f}% late, average gap '
        f'{worst_row["Avg Delay Gap (days)"]:+.2f} days, efficiency index '
        f'{worst_row["Efficiency Index"]:.1f}. <b>{best_row["Shipping Mode"]}</b> leads at '
        f'index {best_row["Efficiency Index"]:.1f}.</div>',
        unsafe_allow_html=True,
    )


# ==========================================================================
# TAB 4 — REGIONAL & MARKET HEATMAPS
# ==========================================================================
with tab_geo:
    st.subheader("Regional & market diagnostics")

    g = group_risk(d, "Order Region").sort_values("Delay Index", ascending=False)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Regions in scope", f"{len(g)}")
    m2.metric("Highest delay index", f"{g.iloc[0]['Delay Index']:.1f}",
              g.iloc[0]["Order Region"])
    m3.metric("Lowest delay index", f"{g.iloc[-1]['Delay Index']:.1f}",
              g.iloc[-1]["Order Region"])
    m4.metric("Spread (max − min)",
              f"{g.iloc[0]['Delay Index'] - g.iloc[-1]['Delay Index']:.1f} pts",
              "regional dispersion")
    st.caption("Delay index = region late risk ÷ selection late risk × 100. "
               "**100 = average of the current selection.**")

    st.divider()
    left, right = st.columns(2)

    with left:
        st.markdown("#### Late risk heatmap — region × market")
        piv = d.pivot_table(index="Order Region", columns="Market",
                            values="Late_delivery_risk", aggfunc="mean") * 100
        piv = piv.dropna(how="all").fillna(0).sort_index()
        fig = px.imshow(piv, text_auto=".1f", aspect="auto",
                        color_continuous_scale="RdYlGn_r",
                        labels=dict(color="Late risk %"),
                        x=piv.columns, y=piv.index)
        fig.update_layout(height=520, margin=dict(t=10, b=40, l=10, r=10),
                          xaxis_title="Market", yaxis_title="Order region")
        st.plotly_chart(fig, width="stretch")

    with right:
        st.markdown("#### Top / bottom regions by delay index")
        top10 = g.head(10)
        bot10 = g.tail(10)
        fig = go.Figure()
        fig.add_bar(name="Highest delay index", y=top10["Order Region"],
                    x=top10["Delay Index"], orientation="h",
                    marker_color=BRAND["late"], text=top10["Delay Index"],
                    texttemplate="%{text:.1f}", textposition="outside")
        fig.add_bar(name="Lowest delay index", y=bot10["Order Region"],
                    x=bot10["Delay Index"], orientation="h",
                    marker_color=BRAND["ok"], text=bot10["Delay Index"],
                    texttemplate="%{text:.1f}", textposition="outside")
        fig.add_vline(x=100, line_dash="dot", line_color="black",
                      annotation_text="index = 100", annotation_font_size=10)
        fig.update_layout(barmode="overlay", height=520, bargap=0.35,
                          legend_orientation="h", legend_y=1.08,
                          margin=dict(t=30, b=10, l=10, r=50),
                          xaxis_title="Delay index (100 = average)")
        st.plotly_chart(fig, width="stretch")

    # --- world map
    st.markdown("#### Geographic delay heatmap")
    cmap = st.radio("Map colour by", ["Late delivery risk (%)",
                                      "On-time delivery rate (%)",
                                      "Average delay gap (days)"],
                    horizontal=True)

    geo = d.groupby(["Order Country", "Country ISO3"], dropna=True).agg(
        Orders=("On Time", "size"),
        **{"Late Risk (%)": ("Late_delivery_risk", "mean")},
        **{"On-Time Rate (%)": ("On Time", "mean")},
        **{"Avg Delay Gap (days)": ("Delivery Delay Gap", "mean")},
    ).reset_index()
    geo["Late Risk (%)"] = (geo["Late Risk (%)"] * 100).round(2)
    geo["On-Time Rate (%)"] = (geo["On-Time Rate (%)"] * 100).round(2)
    geo["Avg Delay Gap (days)"] = geo["Avg Delay Gap (days)"].round(3)
    mapped = geo.dropna(subset=["Country ISO3"])
    unmapped = sorted(geo.loc[geo["Country ISO3"].isna(), "Order Country"].unique())

    metric_col = {"Late delivery risk (%)": "Late Risk (%)",
                  "On-time delivery rate (%)": "On-Time Rate (%)",
                  "Average delay gap (days)": "Avg Delay Gap (days)"}[cmap]
    scale = "RdYlGn_r" if cmap != "On-time delivery rate (%)" else "RdYlGn"

    fig = px.choropleth(
        mapped, locations="Country ISO3", color=metric_col,
        hover_name="Order Country",
        hover_data={"Country ISO3": False, "Orders": ":,",
                    "Late Risk (%)": True, "On-Time Rate (%)": True,
                    "Avg Delay Gap (days)": True},
        color_continuous_scale=scale,
        labels={metric_col: cmap},
    )
    fig.update_layout(height=470, margin=dict(t=0, b=0, l=0, r=0),
                      geo=dict(showframe=False, showcoastlines=True,
                               projection_type="natural earth",
                               bgcolor="rgba(0,0,0,0)"),
                      coloraxis_colorbar_title="%")
    st.plotly_chart(fig, width="stretch")
    if unmapped:
        st.caption(f"Countries without an ISO-3 code (excluded from the map only): "
                   f"{', '.join(unmapped)}")

    # lat/long scatter fallback
    with st.expander("📍 Customer-coordinate delay scatter (alternative view)"):
        step = max(1, len(d) // 40000)
        sample = d.iloc[::step]
        fig = px.scatter_geo(
            sample, lat="Latitude", lon="Longitude",
            color="Late_delivery_risk",
            color_continuous_scale="RdYlGn_r",
            hover_data={"Order City": True, "Order Region": True,
                        "Shipping Mode": True, "Late_delivery_risk": True},
            projection="natural earth",
        )
        fig.update_layout(height=420, margin=dict(t=0, b=0, l=0, r=0),
                          coloraxis_colorbar_title="Risk")
        st.plotly_chart(fig, width="stretch")

    # market efficiency
    st.markdown("#### Market-wise logistics efficiency")
    mk = group_risk(d, "Market").sort_values("Delay Index")
    fig = px.bar(mk, x="Delay Index", y="Market", orientation="h",
                 color="Late Risk (%)", color_continuous_scale="RdYlGn_r",
                 text="Delay Index", hover_data=["Orders", "On-Time Rate (%)",
                                                 "Avg Delay Gap (days)"])
    fig.add_vline(x=100, line_dash="dot", line_color="black",
                  annotation_text="index = 100", annotation_font_size=10)
    fig.update_traces(texttemplate="%{text:.1f}", textposition="outside")
    fig.update_layout(height=300, coloraxis_showscale=False,
                      margin=dict(t=10, b=10, l=10, r=60), showlegend=False)
    st.plotly_chart(fig, width="stretch")

    # country table
    st.markdown("#### Country risk table")
    ctbl = group_risk(d, "Order Country").sort_values("Late Risk (%)", ascending=False)
    ctbl = ctbl[ctbl["Orders"] >= 100]
    st.dataframe(ctbl.head(30).reset_index(drop=True), width="stretch",
                 hide_index=True)
    st.caption(f"{len(ctbl)} countries have ≥100 orders in the current selection.")


# ==========================================================================
# TAB 5 — CUSTOMER SEGMENT IMPACT
# ==========================================================================
with tab_seg:
    st.subheader("Customer segment impact & SLA exposure")

    g = group_risk(d, "Customer Segment").sort_values("Delay Index", ascending=False)
    st.dataframe(g.reset_index(drop=True), width="stretch", hide_index=True)

    st.markdown(
        '<div class="note">🔬 Statistical check on the full dataset: one-way ANOVA of '
        'delay gap across segments gives <b>F = 2.04, p = 0.129</b> — the difference '
        'between segments is <b>not statistically significant</b>. Delay is an '
        'operational (mode/route) phenomenon, not a customer-mix phenomenon.</div>',
        unsafe_allow_html=True,
    )

    st.divider()
    left, right = st.columns(2)

    with left:
        st.markdown("#### Delivery outcome mix by segment")
        ct = pd.crosstab(d["Customer Segment"], d["Delivery Status"],
                         normalize="index") * 100
        for c_ in ["On time", "Early delivery", "Late delivery"]:
            if c_ not in ct:
                ct[c_] = 0.0
        ct = ct[["On time", "Early delivery", "Late delivery"]].reset_index().melt(
            id_vars="Customer Segment", var_name="Delivery Status", value_name="Share")
        fig = px.bar(ct, x="Customer Segment", y="Share", color="Delivery Status",
                     color_discrete_map={"Late delivery": BRAND["late"],
                                         "On time": BRAND["ok"],
                                         "Early delivery": BRAND["early"]},
                     text="Share")
        fig.update_traces(texttemplate="%{text:.0f}%", textposition="inside")
        fig.update_layout(height=360, barmode="stack", legend_orientation="h",
                          legend_y=1.12, margin=dict(t=30, b=10, l=10, r=10),
                          yaxis_title="% of orders")
        st.plotly_chart(fig, width="stretch")

    with right:
        st.markdown("#### SLA exposure — segment × shipping mode")
        piv = d.pivot_table(index="Customer Segment", columns="Shipping Mode",
                            values="Late_delivery_risk", aggfunc="mean") * 100
        piv = piv.dropna(how="all").sort_index()
        fig = px.imshow(piv, text_auto=".1f", aspect="auto",
                        color_continuous_scale="RdYlGn_r",
                        labels=dict(color="Late risk %"))
        fig.update_layout(height=360, margin=dict(t=10, b=40, l=10, r=10),
                          xaxis_title="Shipping mode", yaxis_title="Customer segment")
        st.plotly_chart(fig, width="stretch")

    st.markdown("#### Value at risk by customer segment")
    val = d.groupby("Customer Segment").agg(
        Orders=("On Time", "size"),
        **{"Order Value ($)": ("Order Item Total", "sum")},
        **{"Profit ($)": ("Order Profit Per Order", "sum")},
    ).reset_index()
    late_profit = d[d["Delivery Delay Gap"] > 0].groupby(
        "Customer Segment")["Order Profit Per Order"].sum().rename("Delayed Profit ($)")
    val = val.merge(late_profit, on="Customer Segment")
    money_cols = [c for c in val.columns if c.endswith("($)")]
    val[money_cols] = val[money_cols].round(0)

    fig = go.Figure()
    fig.add_bar(name="Total profit ($)", x=val["Customer Segment"],
                y=val["Profit ($)"], marker_color=BRAND["ok"])
    fig.add_bar(name="Profit on delayed orders ($)", x=val["Customer Segment"],
                y=val["Delayed Profit ($)"], marker_color=BRAND["late"])
    fig.update_layout(barmode="overlay", height=330, legend_orientation="h",
                      legend_y=1.12, margin=dict(t=30, b=10, l=10, r=10),
                      yaxis_title="USD")
    st.plotly_chart(fig, width="stretch")


# ==========================================================================
# TAB 6 — DATA EXPLORER
# ==========================================================================
with tab_data:
    st.subheader("Data explorer")
    st.caption(f"{len(d):,} rows × {d.shape[1]} columns after filtering "
               "(canceled orders excluded).")

    view = st.radio("Show", ["Aggregated table", "Raw records"], horizontal=True)

    if view == "Aggregated table":
        by = st.selectbox("Group by", ["Shipping Mode", "Order Region", "Market",
                                       "Customer Segment", "Order Country",
                                       "Category Name", "Department Name",
                                       "Order Status", "Delivery Status"])
        agg = d.groupby(by).agg(
            Orders=("On Time", "size"),
            **{"On-Time Rate (%)": ("On Time", "mean")},
            **{"Late Risk (%)": ("Late_delivery_risk", "mean")},
            **{"Avg Delay Gap (d)": ("Delivery Delay Gap", "mean")},
            **{"Avg Actual Days": ("Days for shipping (real)", "mean")},
            **{"Avg Scheduled Days": ("Days for shipment (scheduled)", "mean")},
            **{"Order Value ($)": ("Order Item Total", "sum")},
            **{"Profit ($)": ("Order Profit Per Order", "sum")},
        ).reset_index()
        agg["On-Time Rate (%)"] = (agg["On-Time Rate (%)"] * 100).round(2)
        agg["Late Risk (%)"] = (agg["Late Risk (%)"] * 100).round(2)
        for c_ in ["Avg Delay Gap (d)", "Avg Actual Days", "Avg Scheduled Days"]:
            agg[c_] = agg[c_].round(3)
        agg = agg.sort_values("Orders", ascending=False)
        st.dataframe(agg, width="stretch", hide_index=True)
        st.download_button("⬇️ Download aggregated table (CSV)",
                           agg.to_csv(index=False).encode("utf-8"),
                           "apl_aggregated.csv", "text/csv",
                           width="stretch")
    else:
        sample = d.head(5000)
        st.dataframe(sample, width="stretch", height=420)
        st.download_button("⬇️ Download filtered records (CSV)",
                           d.to_csv(index=False).encode("utf-8"),
                           "apl_filtered.csv", "text/csv")

st.divider()
st.caption(
    "APL Logistics (KWE Group) — Delivery Performance, Delay Risk & Logistics "
    "Efficiency Analysis  •  Source: APL_Logistics.csv (180,519 records)  •  "
    "Delay gap = actual − scheduled shipping days"
)
