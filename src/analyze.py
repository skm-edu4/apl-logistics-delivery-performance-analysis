"""
APL Logistics — Analytical Engine
=================================
Computes every KPI, diagnostic table and figure required by the project
specification and stores them under ``outputs/`` so both the research paper
and the Streamlit dashboard read from one single source of truth.

Run:  python src/analyze.py
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "apl_logistics_clean.csv"
DATA_GZ = ROOT / "data" / "apl_logistics_clean.csv.gz"
OUT = ROOT / "outputs"
FIG = OUT / "figures"
TAB = OUT / "tables"

sns.set_theme(style="whitegrid", palette="deep")
plt.rcParams.update({"figure.dpi": 130, "font.size": 9})

BRAND = {"late": "#d64545", "ok": "#2e8b57", "early": "#3b7dd8", "neutral": "#7f8c8d"}


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def save_fig(fig: plt.Figure, name: str) -> None:
    fig.tight_layout()
    fig.savefig(FIG / f"{name}.png", bbox_inches="tight")
    plt.close(fig)


def mode_efficiency(sub: pd.DataFrame) -> float:
    """Shipping Mode Efficiency Index (0-100).

    Composite of (a) share of shipments delivered at or ahead of schedule and
    (b) average delay gap normalised against the worst-performing mode.
    """
    on_time = sub["On Time"].mean() * 100
    mean_gap = sub["Delivery Delay Gap"].mean()
    return on_time, mean_gap


def main() -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    TAB.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(DATA if DATA.exists() else DATA_GZ, encoding="utf-8")
    delivered = df[df["Delivery Status"] != "Canceled"].copy()
    n_all, n_del = len(df), len(delivered)

    # =====================================================================
    # 1. OVERALL DELIVERY PERFORMANCE
    # =====================================================================
    status_counts = delivered["Delivery Status"].value_counts()
    on_time_rate = delivered["On Time"].mean() * 100
    strict_on_time = (delivered["Delivery Delay Gap"] == 0).mean() * 100
    early_rate = (delivered["Delivery Delay Gap"] < 0).mean() * 100
    late_rate = (delivered["Delivery Delay Gap"] > 0).mean() * 100
    avg_delay_all = delivered["Delivery Delay Gap"].mean()
    avg_delay_late = delivered.loc[delivered["Delivery Delay Gap"] > 0, "Delivery Delay Gap"].mean()
    risk_ratio = delivered["Late_delivery_risk"].mean()
    total_orders_value = delivered["Order Item Total"].sum()
    profit_at_risk = delivered.loc[
        delivered["Delivery Delay Gap"] > 0, "Order Profit Per Order"
    ].sum()

    kpis = {
        "orders_total": int(n_all),
        "orders_delivered": int(n_del),
        "orders_canceled": int(n_all - n_del),
        "on_time_delivery_rate_pct": round(on_time_rate, 2),
        "strict_on_time_rate_pct": round(strict_on_time, 2),
        "early_delivery_rate_pct": round(early_rate, 2),
        "late_delivery_rate_pct": round(late_rate, 2),
        "average_delivery_delay_days": round(avg_delay_all, 3),
        "average_delay_days_among_late": round(avg_delay_late, 3),
        "late_delivery_risk_ratio": round(risk_ratio, 4),
        "late_delivery_risk_pct": round(risk_ratio * 100, 2),
        "total_order_value": round(float(total_orders_value), 2),
        "profit_exposed_to_delay": round(float(profit_at_risk), 2),
        "avg_delay_gap_days": round(float(delivered["Delivery Delay Gap"].mean()), 3),
        "median_delay_gap_days": float(delivered["Delivery Delay Gap"].median()),
    }

    # Figure: delivery status composition
    fig, ax = plt.subplots(figsize=(6.2, 3.6))
    order = ["On time", "Early delivery", "Late delivery"]
    vals = [status_counts.get(k, 0) for k in order]
    bars = ax.bar(order, vals, color=[BRAND["ok"], BRAND["early"], BRAND["late"]])
    ax.bar_label(bars, fmt="%s", padding=2, fontsize=9)
    ax.set_ylabel("Orders")
    ax.set_title("Delivery status composition (canceled orders excluded)", fontweight="bold")
    save_fig(fig, "01_delivery_status")

    # Figure: delay gap distribution
    fig, ax = plt.subplots(figsize=(7.0, 3.8))
    gap_vc = delivered["Delivery Delay Gap"].value_counts().sort_index()
    colors = [BRAND["early"] if g < 0 else BRAND["ok"] if g == 0 else BRAND["late"] for g in gap_vc.index]
    bars = ax.bar(gap_vc.index.astype(str), gap_vc.values, color=colors)
    ax.bar_label(bars, fmt="%d", padding=2, fontsize=8)
    ax.set_xlabel("Delivery Delay Gap (actual − scheduled, days)")
    ax.set_ylabel("Orders")
    ax.set_title("Distribution of the delivery delay gap", fontweight="bold")
    save_fig(fig, "02_delay_gap_hist")

    # =====================================================================
    # 2. SHIPPING MODE EFFICIENCY
    # =====================================================================
    rows = []
    for mode, sub in delivered.groupby("Shipping Mode"):
        ot, mg = mode_efficiency(sub)
        rows.append({
            "Shipping Mode": mode,
            "Orders": len(sub),
            "On-Time Rate (%)": round(ot, 2),
            "Late Rate (%)": round((sub["Delivery Delay Gap"] > 0).mean() * 100, 2),
            "Early Rate (%)": round((sub["Delivery Delay Gap"] < 0).mean() * 100, 2),
            "Avg Delay Gap (days)": round(mg, 3),
            "Max Delay Gap (days)": int(sub["Delivery Delay Gap"].max()),
            "Late Risk Ratio": round(sub["Late_delivery_risk"].mean(), 4),
            "Avg Actual Days": round(sub["Days for shipping (real)"].mean(), 3),
            "Avg Scheduled Days": round(sub["Days for shipment (scheduled)"].mean(), 3),
        })
    mode_tbl = pd.DataFrame(rows).sort_values("Avg Delay Gap (days)", ascending=False)

    # Efficiency index: 0.5 * on-time share + 0.5 * (1 - normalised avg delay)
    worst = mode_tbl["Avg Delay Gap (days)"].max()
    best = mode_tbl["Avg Delay Gap (days)"].min()
    span = max(worst - best, 1e-9)
    mode_tbl["Efficiency Index (0-100)"] = (
        0.5 * mode_tbl["On-Time Rate (%)"] + 0.5 * (1 - (mode_tbl["Avg Delay Gap (days)"] - best) / span) * 100
    ).round(1)
    mode_tbl = mode_tbl.sort_values("Efficiency Index (0-100)", ascending=False)
    mode_tbl.to_csv(TAB / "shipping_mode_efficiency.csv", index=False)

    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    m = mode_tbl.sort_values("Avg Delay Gap (days)")
    b1 = axes[0].barh(m["Shipping Mode"], m["Avg Delay Gap (days)"], color="#3b7dd8")
    axes[0].bar_label(b1, fmt="%.2f", padding=3, fontsize=9)
    axes[0].set_xlabel("Mean delay gap (days)")
    axes[0].set_title("Mean delay gap by shipping mode", fontweight="bold")
    axes[0].set_xlim(0, m["Avg Delay Gap (days)"].max() * 1.25)

    m2 = mode_tbl.sort_values("Efficiency Index (0-100)")
    b2 = axes[1].barh(m2["Shipping Mode"], m2["Efficiency Index (0-100)"], color="#2e8b57")
    axes[1].bar_label(b2, fmt="%.1f", padding=3, fontsize=9)
    axes[1].set_xlabel("Efficiency index (0-100)")
    axes[1].set_title("Shipping mode efficiency index", fontweight="bold")
    axes[1].set_xlim(0, 110)
    save_fig(fig, "03_shipping_mode")

    # Mode x status stacked share
    ct = pd.crosstab(delivered["Shipping Mode"], delivered["Delivery Status"], normalize="index") * 100
    ct = ct[["On time", "Early delivery", "Late delivery"]]
    fig, ax = plt.subplots(figsize=(7.2, 4))
    left = np.zeros(len(ct))
    palette = {"On time": BRAND["ok"], "Early delivery": BRAND["early"], "Late delivery": BRAND["late"]}
    for col in ct.columns:
        ax.barh(ct.index, ct[col], left=left, label=col, color=palette[col])
        for i, v in enumerate(ct[col]):
            if v > 6:
                ax.text(left[i] + v / 2, i, f"{v:.0f}%", ha="center", va="center",
                        color="white", fontsize=9, fontweight="bold")
        left += ct[col].values
    ax.set_xlabel("% of shipments")
    ax.set_title("Delivery outcome mix by shipping mode", fontweight="bold")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.28), ncol=3, frameon=False)
    save_fig(fig, "04_mode_status_mix")

    # =====================================================================
    # 3. REGIONAL & MARKET DIAGNOSTICS
    # =====================================================================
    def risk_table(col: str, label: str) -> pd.DataFrame:
        g = delivered.groupby(col).agg(
            Orders=("On Time", "size"),
            **{"On-Time Rate (%)": ("On Time", "mean")},
            **{"Avg Delay Gap (days)": ("Delivery Delay Gap", "mean")},
            **{"Late Risk Ratio": ("Late_delivery_risk", "mean")},
            **{"Avg Actual Days": ("Days for shipping (real)", "mean")},
            **{"Avg Scheduled Days": ("Days for shipment (scheduled)", "mean")},
        ).reset_index()
        g["On-Time Rate (%)"] = (g["On-Time Rate (%)"] * 100).round(2)
        g["Late Risk Ratio"] = g["Late Risk Ratio"].round(4)
        g["Avg Delay Gap (days)"] = g["Avg Delay Gap (days)"].round(3)
        g["Avg Actual Days"] = g["Avg Actual Days"].round(3)
        g["Avg Scheduled Days"] = g["Avg Scheduled Days"].round(3)
        # Regional Delay Index: late risk relative to the network average (100 = average)
        g[label] = (g["Late Risk Ratio"] / risk_ratio * 100).round(1)
        return g.sort_values(label, ascending=False)

    region_tbl = risk_table("Order Region", "Regional Delay Index")
    market_tbl = risk_table("Market", "Market Delay Index")
    country_tbl = risk_table("Order Country", "Country Delay Index")
    segment_tbl = risk_table("Customer Segment", "Segment Delay Index")

    region_tbl.to_csv(TAB / "regional_delay_index.csv", index=False)
    market_tbl.to_csv(TAB / "market_efficiency.csv", index=False)
    country_tbl.to_csv(TAB / "country_delay_index.csv", index=False)
    segment_tbl.to_csv(TAB / "customer_segment_impact.csv", index=False)

    # Regional heatmap: region x market late risk
    piv = delivered.pivot_table(index="Order Region", columns="Market",
                                values="Late_delivery_risk", aggfunc="mean") * 100
    piv = piv.dropna(how="all").fillna(0)
    fig, ax = plt.subplots(figsize=(9, 7.5))
    sns.heatmap(piv, annot=True, fmt=".1f", cmap="RdYlGn_r", linewidths=0.4,
                cbar_kws={"label": "Late delivery risk %"}, ax=ax)
    ax.set_title("Late delivery risk (%) — Order Region × Market", fontweight="bold")
    ax.set_xlabel("Market")
    ax.set_ylabel("Order region")
    save_fig(fig, "05_region_market_heatmap")

    # Top / bottom regions by delay index
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.2))
    top = region_tbl.head(10).iloc[::-1]
    bot = region_tbl.tail(10).iloc[::-1]
    for ax, d, title, color in (
        (axes[0], top, "Highest delay index regions", BRAND["late"]),
        (axes[1], bot, "Lowest delay index regions", BRAND["ok"]),
    ):
        bars = ax.barh(d["Order Region"], d["Regional Delay Index"], color=color)
        ax.bar_label(bars, fmt="%.0f", padding=3, fontsize=8)
        ax.axvline(100, color="black", ls="--", lw=1)
        ax.set_xlabel("Regional delay index (100 = network average)")
        ax.set_title(title, fontweight="bold")
        ax.set_xlim(0, max(d["Regional Delay Index"].max() * 1.18, 110))
    save_fig(fig, "06_region_index")

    # Market efficiency bars
    fig, ax = plt.subplots(figsize=(7.4, 4))
    m = market_tbl.sort_values("Market Delay Index")
    bars = ax.barh(m["Market"], m["Market Delay Index"], color="#8e44ad")
    ax.bar_label(bars, fmt="%.1f", padding=3, fontsize=9)
    ax.axvline(100, color="black", ls="--", lw=1)
    ax.set_xlabel("Market delay index (100 = network average)")
    ax.set_title("Market-wise logistics delay index", fontweight="bold")
    ax.set_xlim(0, m["Market Delay Index"].max() * 1.2)
    save_fig(fig, "07_market_index")

    # Geographic scatter of delay risk
    fig, ax = plt.subplots(figsize=(9, 4.6))
    sc = ax.scatter(delivered["Longitude"], delivered["Latitude"],
                    c=delivered["Late_delivery_risk"], cmap="RdYlGn_r",
                    s=4, alpha=0.45, linewidths=0)
    cb = fig.colorbar(sc, ax=ax)
    cb.set_label("Late delivery risk (0/1)")
    ax.set_xlabel("Longitude")
    ax.set_ylabel("Latitude")
    ax.set_title("Geographic distribution of delivery delay risk", fontweight="bold")
    save_fig(fig, "08_geo_risk")

    # =====================================================================
    # 4. CUSTOMER SEGMENT IMPACT
    # =====================================================================
    seg_ct = pd.crosstab(delivered["Customer Segment"], delivered["Delivery Status"],
                         normalize="index") * 100
    fig, ax = plt.subplots(figsize=(7.4, 4))
    seg_ct = seg_ct[["On time", "Early delivery", "Late delivery"]]
    left = np.zeros(len(seg_ct))
    for col in seg_ct.columns:
        ax.bar(seg_ct.index, seg_ct[col], bottom=left, label=col, color=palette[col])
        for i, v in enumerate(seg_ct[col]):
            if v > 6:
                ax.text(i, left[i] + v / 2, f"{v:.0f}%", ha="center", va="center",
                        color="white", fontweight="bold")
        left += seg_ct[col].values
    ax.set_ylabel("% of orders")
    ax.set_title("Delivery outcomes by customer segment", fontweight="bold")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.24), ncol=3, frameon=False)
    save_fig(fig, "09_segment")

    # Segment x shipping mode late risk (SLA exposure)
    seg_mode = delivered.pivot_table(index="Customer Segment", columns="Shipping Mode",
                                     values="Late_delivery_risk", aggfunc="mean") * 100
    fig, ax = plt.subplots(figsize=(7.4, 3.4))
    sns.heatmap(seg_mode, annot=True, fmt=".1f", cmap="RdYlGn_r", linewidths=0.4, ax=ax)
    ax.set_title("Late delivery risk (%) — Customer segment × Shipping mode", fontweight="bold")
    save_fig(fig, "10_segment_mode_heatmap")

    # =====================================================================
    # 5. DRIVERS: category, department, payment type, order status
    # =====================================================================
    def driver_table(col: str, top_n: int | None = None) -> pd.DataFrame:
        g = delivered.groupby(col).agg(
            Orders=("On Time", "size"),
            **{"Late Risk Ratio": ("Late_delivery_risk", "mean")},
            **{"Avg Delay Gap (days)": ("Delivery Delay Gap", "mean")},
        ).reset_index()
        g = g[g["Orders"] >= 200]
        g["Late Risk Ratio"] = g["Late Risk Ratio"].round(4)
        g["Avg Delay Gap (days)"] = g["Avg Delay Gap (days)"].round(3)
        return g.sort_values("Late Risk Ratio", ascending=False)

    cat_tbl = driver_table("Category Name")
    dept_tbl = driver_table("Department Name")
    type_tbl = driver_table("Type")
    status_tbl = driver_table("Order Status")
    cat_tbl.to_csv(TAB / "category_delay.csv", index=False)
    dept_tbl.to_csv(TAB / "department_delay.csv", index=False)
    type_tbl.to_csv(TAB / "payment_type_delay.csv", index=False)
    status_tbl.to_csv(TAB / "order_status_delay.csv", index=False)

    # Payment type & order status late risk
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.9))
    for ax, tbl, col, title in (
        (axes[0], type_tbl, "Type", "Late risk by payment type"),
        (axes[1], status_tbl, "Order Status", "Late risk by order status"),
    ):
        t = tbl.sort_values("Late Risk Ratio")
        bars = ax.barh(t[col], t["Late Risk Ratio"] * 100, color="#e67e22")
        ax.bar_label(bars, fmt="%.1f", padding=3, fontsize=8)
        ax.axvline(risk_ratio * 100, color="black", ls="--", lw=1)
        ax.set_xlabel("Late delivery risk %")
        ax.set_title(title, fontweight="bold")
        ax.set_xlim(0, max(t["Late Risk Ratio"] * 100) * 1.22)
    save_fig(fig, "11_payment_order_status")

    # Top delayed categories
    fig, ax = plt.subplots(figsize=(8, 4.4))
    t = cat_tbl.head(12).iloc[::-1]
    bars = ax.barh(t["Category Name"], t["Late Risk Ratio"] * 100, color="#16a085")
    ax.bar_label(bars, fmt="%.1f", padding=3, fontsize=8)
    ax.axvline(risk_ratio * 100, color="black", ls="--", lw=1)
    ax.set_xlabel("Late delivery risk % (dashed = network average)")
    ax.set_title("Top 12 product categories by delay risk", fontweight="bold")
    ax.set_xlim(0, max(t["Late Risk Ratio"] * 100) * 1.2)
    save_fig(fig, "12_category_risk")

    # =====================================================================
    # 6. SCHEDULED VS ACTUAL BY MODE + SLA COMPLIANCE
    # =====================================================================
    fig, ax = plt.subplots(figsize=(7.6, 4))
    x = np.arange(len(mode_tbl))
    w = 0.36
    ax.bar(x - w / 2, mode_tbl["Avg Scheduled Days"], w, label="Scheduled days", color="#95a5a6")
    ax.bar(x + w / 2, mode_tbl["Avg Actual Days"], w, label="Actual days", color="#2c3e50")
    for i, r in mode_tbl.reset_index(drop=True).iterrows():
        ax.text(i + w / 2, r["Avg Actual Days"] + 0.06, f"+{r['Avg Delay Gap (days)']:.2f}",
                ha="center", fontsize=8.5, color=BRAND["late"], fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(mode_tbl["Shipping Mode"])
    ax.set_ylabel("Days")
    ax.set_title("Scheduled vs actual shipping time by mode", fontweight="bold")
    ax.legend(frameon=False)
    save_fig(fig, "13_scheduled_vs_actual")

    # SLA compliance by mode
    fig, ax = plt.subplots(figsize=(7.2, 3.9))
    m = mode_tbl.sort_values("On-Time Rate (%)")
    bars = ax.barh(m["Shipping Mode"], m["On-Time Rate (%)"], color=BRAND["ok"])
    ax.bar_label(bars, fmt="%.1f%%", padding=3, fontsize=9)
    ax.set_xlabel("On-time delivery rate %")
    ax.set_title("SLA compliance (on-time delivery rate) by shipping mode", fontweight="bold")
    ax.set_xlim(0, 118)
    save_fig(fig, "14_sla_compliance")

    # =====================================================================
    # 7. ADVANCED DIAGNOSTICS
    # =====================================================================
    # Delay risk vs. scheduled commitment: is a tighter promise harder to keep?
    promise = delivered.groupby("Days for shipment (scheduled)").agg(
        Orders=("On Time", "size"),
        **{"Late Risk (%)": ("Late_delivery_risk", "mean")},
        **{"Avg Delay Gap (days)": ("Delivery Delay Gap", "mean")},
    ).reset_index()
    promise["Late Risk (%)"] = (promise["Late Risk (%)"] * 100).round(2)
    promise["Avg Delay Gap (days)"] = promise["Avg Delay Gap (days)"].round(3)
    promise.to_csv(TAB / "promise_vs_risk.csv", index=False)

    # Concentration: share of all delayed orders from the worst regions/countries
    delayed = delivered[delivered["Delivery Delay Gap"] > 0]
    region_share = (delayed["Order Region"].value_counts(normalize=True) * 100).round(2)
    country_share = (delayed["Order Country"].value_counts(normalize=True) * 100).round(2)

    # Value at risk: orders late AND profitable
    kpis["delayed_orders"] = int(len(delayed))
    kpis["delayed_order_value"] = round(float(delayed["Order Item Total"].sum()), 2)
    kpis["avg_delay_gap_delayed_only"] = round(float(delayed["Delivery Delay Gap"].mean()), 3)
    kpis["worst_region"] = str(region_tbl.iloc[0]["Order Region"])
    kpis["worst_region_delay_index"] = float(region_tbl.iloc[0]["Regional Delay Index"])
    kpis["best_region"] = str(region_tbl.iloc[-1]["Order Region"])
    kpis["best_region_delay_index"] = float(region_tbl.iloc[-1]["Regional Delay Index"])
    kpis["best_mode"] = str(mode_tbl.iloc[0]["Shipping Mode"])
    kpis["best_mode_index"] = float(mode_tbl.iloc[0]["Efficiency Index (0-100)"])
    kpis["worst_mode"] = str(mode_tbl.iloc[-1]["Shipping Mode"])
    kpis["worst_mode_index"] = float(mode_tbl.iloc[-1]["Efficiency Index (0-100)"])
    kpis["top_delay_region_share_pct"] = float(region_share.iloc[0])
    kpis["top_delay_regions"] = [str(i) for i in region_share.head(5).index]
    kpis["top_delay_countries"] = [str(i) for i in country_share.head(5).index]

    # Statistical test: do shipping modes differ significantly in delay risk?
    from scipy.stats import chi2_contingency

    ct_risk = pd.crosstab(delivered["Shipping Mode"], delivered["Late_delivery_risk"])
    chi2, p, dof, _ = chi2_contingency(ct_risk)
    kpis["chi2_shipping_mode_vs_late_risk"] = round(float(chi2), 2)
    kpis["chi2_p_value"] = float(p)
    kpis["chi2_dof"] = int(dof)

    ct_region = pd.crosstab(delivered["Order Region"], delivered["Late_delivery_risk"])
    chi2_r, p_r, dof_r, _ = chi2_contingency(ct_region)
    kpis["chi2_region_vs_late_risk"] = round(float(chi2_r), 2)
    kpis["chi2_region_p_value"] = float(p_r)

    # One-way ANOVA: delay gap differs across segments?
    from scipy.stats import f_oneway

    groups = [g["Delivery Delay Gap"].values for _, g in delivered.groupby("Customer Segment")]
    f_stat, p_seg = f_oneway(*groups)
    kpis["anova_segment_f"] = round(float(f_stat), 3)
    kpis["anova_segment_p"] = float(p_seg)

    # Correlation between actual and scheduled days
    kpis["corr_actual_vs_scheduled"] = round(
        float(delivered["Days for shipping (real)"].corr(delivered["Days for shipment (scheduled)"])), 3
    )

    # =====================================================================
    # 7b. DRIVER EFFECT SIZES (Cramér's V) — what actually explains the risk
    # =====================================================================
    def cramers_v(x: pd.Series, y: pd.Series) -> tuple[float, float, int]:
        ct = pd.crosstab(x, y)
        chi2, p, dof, _ = chi2_contingency(ct)
        n = ct.to_numpy().sum()
        v = float(np.sqrt(chi2 / (n * min(ct.shape[0] - 1, ct.shape[1] - 1))))
        return round(v, 4), float(p), int(dof)

    drivers = [
        ("Shipping Mode", "Shipping mode"),
        ("Order Region", "Order region"),
        ("Market", "Market"),
        ("Customer Segment", "Customer segment"),
        ("Order Country", "Order country"),
        ("Category Name", "Product category"),
        ("Department Name", "Department"),
        ("Type", "Payment type"),
        ("Order Status", "Order stage"),
        ("Days for shipment (scheduled)", "Scheduled commitment (days)"),
    ]
    effect_rows = []
    y = delivered["Late_delivery_risk"]
    for col, label in drivers:
        v, p, dof = cramers_v(delivered[col], y)
        effect_rows.append({
            "Driver": label,
            "Levels": int(delivered[col].nunique()),
            "Cramers V": v,
            "Chi-Square": round(float(chi2_contingency(pd.crosstab(delivered[col], y))[0]), 1),
            "p-value": p,
            "dof": dof,
            "Interpretation": ("Large" if v >= 0.3 else "Medium" if v >= 0.1
                               else "Small" if v >= 0.05 else "Negligible"),
        })
    effect_tbl = pd.DataFrame(effect_rows).sort_values("Cramers V", ascending=False)
    effect_tbl.to_csv(TAB / "driver_effect_sizes.csv", index=False)
    kpis["effect_size_table"] = effect_rows

    fig, ax = plt.subplots(figsize=(8, 4.4))
    e = effect_tbl.iloc[::-1]
    bars = ax.barh(e["Driver"], e["Cramers V"],
                   color=[BRAND["late"] if v >= 0.3 else "#f39c12" if v >= 0.1
                          else "#95a5a6" for v in e["Cramers V"]])
    ax.bar_label(bars, fmt="%.3f", padding=3, fontsize=9)
    ax.axvline(0.3, color="black", ls=":", lw=1)
    ax.axvline(0.1, color="grey", ls=":", lw=1)
    ax.set_xlabel("Cramér's V  (0 = no association, 1 = perfect)")
    ax.set_title("What actually explains late_delivery_risk?", fontweight="bold")
    ax.set_xlim(0, max(effect_tbl["Cramers V"]) * 1.2)
    save_fig(fig, "15_effect_sizes")

    # =====================================================================
    # 7c. PROMISE RECALIBRATION SCENARIO
    # =====================================================================
    actual = delivered["Days for shipping (real)"]
    scenarios = {}
    scenarios["Current promise table"] = (actual <= delivered["Days for shipment (scheduled)"]).mean() * 100
    mode_median = delivered.groupby("Shipping Mode")["Days for shipping (real)"].transform("median")
    mode_mean_ceil = np.ceil(
        delivered.groupby("Shipping Mode")["Days for shipping (real)"].transform("mean"))
    mode_p90 = delivered.groupby("Shipping Mode")["Days for shipping (real)"].transform(
        lambda s: s.quantile(0.9))
    scenarios["Promise = mode median actual"] = (actual <= mode_median).mean() * 100
    scenarios["Promise = ceil(mode mean actual)"] = (actual <= mode_mean_ceil).mean() * 100
    scenarios["Promise = mode p90 actual"] = (actual <= mode_p90).mean() * 100

    recalc = pd.DataFrame([
        {"Scenario": k, "On-Time Rate (%)": round(v, 2),
         "Lift vs current (pp)": round(v - scenarios["Current promise table"], 2)}
        for k, v in scenarios.items()
    ])
    recalc.to_csv(TAB / "promise_recalibration.csv", index=False)
    kpis["promise_recalibration"] = {
        k: round(v, 2) for k, v in scenarios.items()}
    kpis["promise_recalibration_lift_pp"] = round(
        scenarios["Promise = ceil(mode mean actual)"] - scenarios["Current promise table"], 2)

    # Volume vs delay contribution by mode
    vol = (delivered["Shipping Mode"].value_counts(normalize=True) * 100).round(1)
    late_share = (delivered.loc[delivered["Delivery Delay Gap"] > 0, "Shipping Mode"]
                  .value_counts(normalize=True) * 100).round(1)
    mix = pd.DataFrame({"Volume Share (%)": vol, "Share of Late Orders (%)": late_share}).fillna(0)
    mix["Delay Concentration Ratio"] = (
        mix["Share of Late Orders (%)"] / mix["Volume Share (%)"]).round(2)
    mix = mix.reset_index(names="Shipping Mode")
    mix.to_csv(TAB / "mode_delay_concentration.csv", index=False)
    kpis["expedited_share_of_volume_pct"] = float(
        vol.get("First Class", 0) + vol.get("Second Class", 0))
    kpis["expedited_share_of_delays_pct"] = float(
        late_share.get("First Class", 0) + late_share.get("Second Class", 0))

    # =====================================================================
    # 8. WRITE OUTPUTS
    # =====================================================================
    kpi_rows = [
        ("On-Time Delivery Rate (%)", f"{on_time_rate:.2f}", "% of orders delivered within (or ahead of) schedule"),
        ("Strict On-Time Rate (%)", f"{strict_on_time:.2f}", "% of orders delivered exactly on the scheduled day"),
        ("Early Delivery Rate (%)", f"{early_rate:.2f}", "% of orders delivered ahead of schedule"),
        ("Average Delivery Delay (Days)", f"{avg_delay_all:.3f}", "Mean actual − scheduled days across delivered orders"),
        ("Avg Delay Among Late Orders (Days)", f"{avg_delay_late:.3f}", "Mean excess days for orders that were delayed"),
        ("Late Delivery Risk Ratio", f"{risk_ratio:.4f}", "Proportion of shipments flagged as late"),
        ("Shipping Mode Efficiency Index", f"{mode_tbl['Efficiency Index (0-100)'].min():.1f} – {mode_tbl['Efficiency Index (0-100)'].max():.1f}", "0-100 composite across the four modes"),
        ("Regional Delay Index", f"{region_tbl['Regional Delay Index'].min():.1f} – {region_tbl['Regional Delay Index'].max():.1f}", "Late risk vs network average (100 = average)"),
    ]
    pd.DataFrame(kpi_rows, columns=["KPI", "Value", "Description"]).to_csv(
        TAB / "kpi_summary.csv", index=False
    )

    for name, tbl in {
        "delivery_status": status_counts.rename("Orders").reset_index().rename(
            columns={"index": "Delivery Status", "Delivery Status": "Delivery Status"}
        ),
    }.items():
        tbl.to_csv(TAB / f"{name}.csv", index=False)

    (OUT / "kpis.json").write_text(json.dumps(kpis, indent=2), encoding="utf-8")

    # Console summary
    print("=" * 70)
    print("APL LOGISTICS — KPI SUMMARY")
    print("=" * 70)
    for k, v in kpis.items():
        print(f"{k:42s} {v}")
    print("\nShipping mode efficiency:\n", mode_tbl.to_string(index=False))
    print("\nRegional delay index:\n", region_tbl.to_string(index=False))
    print("\nCustomer segment impact:\n", segment_tbl.to_string(index=False))
    print("\nPromise vs risk:\n", promise.to_string(index=False))
    print(f"\nFigures -> {FIG}\nTables  -> {TAB}")


if __name__ == "__main__":
    main()
