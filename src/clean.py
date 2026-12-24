"""
APL Logistics — Data Cleaning & Validation
==========================================
Reads the raw source file, applies standardisation and validation rules,
and writes a UTF-8 analytic dataset plus a machine-readable cleaning report.

Run:  python src/clean.py
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = Path("/Users/skm/Downloads/APL_Logistics.csv")
OUT_DIR = ROOT / "data"
OUT_CSV = OUT_DIR / "apl_logistics_clean.csv"
OUT_GZ = OUT_DIR / "apl_logistics_clean.csv.gz"   # repo-friendly copy (GitHub size limits)
OUT_REPORT = OUT_DIR / "cleaning_report.json"

# --------------------------------------------------------------------------
# 1. Standardisation dictionaries
# --------------------------------------------------------------------------

# Region labels contain stray double spaces / trailing whitespace in the source.
REGION_MAP = {
    "South of  USA ": "South of USA",
    "US Center ": "US Center",
    "West of USA ": "West of USA",
}

# Source file stores country names in Spanish; translate to English so that
# dashboards, charts and the research paper use one consistent vocabulary.
COUNTRY_MAP = {
    "Afganistán": "Afghanistan", "Alemania": "Germany", "Arabia Saudí": "Saudi Arabia",
    "Argelia": "Algeria", "Azerbaiyán": "Azerbaijan", "Bangladés": "Bangladesh",
    "Baréin": "Bahrain", "Belice": "Belize", "Benín": "Benin",
    "Bielorrusia": "Belarus", "Bosnia y Herzegovina": "Bosnia and Herzegovina",
    "Botsuana": "Botswana", "Bután": "Bhutan", "Bélgica": "Belgium",
    "Camboya": "Cambodia", "Camerún": "Cameroon", "Chipre": "Cyprus",
    "Corea del Sur": "South Korea", "Costa de Marfil": "Ivory Coast",
    "Croacia": "Croatia", "Egipto": "Egypt", "Emiratos Árabes Unidos": "United Arab Emirates",
    "Eslovaquia": "Slovakia", "Eslovenia": "Slovenia", "España": "Spain",
    "Estados Unidos": "United States", "Etiopía": "Ethiopia",
    "Filipinas": "Philippines", "Finlandia": "Finland", "Francia": "France",
    "Gabón": "Gabon", "Grecia": "Greece", "Guayana Francesa": "French Guiana",
    "Guinea Ecuatorial": "Equatorial Guinea", "Haití": "Haiti",
    "Hungría": "Hungary", "Irak": "Iraq", "Irlanda": "Ireland", "Irán": "Iran",
    "Italia": "Italy", "Japón": "Japan", "Jordania": "Jordan",
    "Kazajistán": "Kazakhstan", "Kirguistán": "Kyrgyzstan", "Lesoto": "Lesotho",
    "Libia": "Libya", "Lituania": "Lithuania", "Luxemburgo": "Luxembourg",
    "Líbano": "Lebanon", "Macedonia": "North Macedonia", "Malasia": "Malaysia",
    "Marruecos": "Morocco", "Moldavia": "Moldova", "Myanmar (Birmania)": "Myanmar",
    "México": "Mexico", "Nueva Zelanda": "New Zealand", "Níger": "Niger",
    "Omán": "Oman", "Pakistán": "Pakistan", "Panamá": "Panama",
    "Papúa Nueva Guinea": "Papua New Guinea", "Países Bajos": "Netherlands",
    "Perú": "Peru", "Polonia": "Poland", "Reino Unido": "United Kingdom",
    "República Centroafricana": "Central African Republic",
    "República Checa": "Czech Republic",
    "República Democrática del Congo": "Democratic Republic of the Congo",
    "República Dominicana": "Dominican Republic",
    "República de Gambia": "The Gambia", "República del Congo": "Republic of the Congo",
    "Rumania": "Romania", "Rusia": "Russia", "Sierra Leona": "Sierra Leone",
    "Siria": "Syria", "Suazilandia": "Eswatini", "SudAfrica": "South Africa",
    "Sudán": "Sudan", "Sudán del Sur": "South Sudan", "Suecia": "Sweden",
    "Suiza": "Switzerland", "Surinam": "Suriname", "Sáhara Occidental": "Western Sahara",
    "Tailandia": "Thailand", "Taiwán": "Taiwan", "Tayikistán": "Tajikistan",
    "Trinidad y Tobago": "Trinidad and Tobago", "Turkmenistán": "Turkmenistan",
    "Turquía": "Turkey", "Túnez": "Tunisia", "Ucrania": "Ukraine",
    "Uzbekistán": "Uzbekistan", "Yibuti": "Djibouti", "Zimbabue": "Zimbabwe",
    "Brasil": "Brazil", "Dinamarca": "Denmark", "Kenia": "Kenya",
    "Noruega": "Norway", "Ruanda": "Rwanda", "Singapur": "Singapore",
}

# ISO-3166 alpha-3 codes used for the world map in the Streamlit dashboard.
ISO3_MAP = {
    "Afghanistan": "AFG", "Albania": "ALB", "Algeria": "DZA", "Angola": "AGO",
    "Argentina": "ARG", "Armenia": "ARM", "Australia": "AUS", "Austria": "AUT",
    "Azerbaijan": "AZE", "Bahrain": "BHR", "Bangladesh": "BGD", "Barbados": "BRB",
    "Belarus": "BLR", "Belgium": "BEL", "Belize": "BLZ", "Benin": "BEN",
    "Bhutan": "BTN", "Bolivia": "BOL", "Bosnia and Herzegovina": "BIH",
    "Botswana": "BWA", "Brazil": "BRA", "Bulgaria": "BGR", "Burkina Faso": "BFA",
    "Burundi": "BDI", "Cambodia": "KHM", "Cameroon": "CMR", "Canada": "CAN",
    "Central African Republic": "CAF", "Chad": "TCD", "Chile": "CHL",
    "China": "CHN", "Colombia": "COL", "Costa Rica": "CRI",
    "Côte d'Ivoire": "CIV", "Ivory Coast": "CIV", "Croatia": "HRV",
    "Cyprus": "CYP", "Czech Republic": "CZE", "Congo (Kinshasa)": "COD",
    "Democratic Republic of the Congo": "COD", "Denmark": "DNK",
    "Dominican Republic": "DOM", "Ecuador": "ECU", "Egypt": "EGY",
    "El Salvador": "SLV", "Equatorial Guinea": "GNQ", "Eritrea": "ERI",
    "Estonia": "EST", "Eswatini": "SWZ", "Ethiopia": "ETH", "Finland": "FIN",
    "France": "FRA", "Gabon": "GAB", "Gambia": "GMB", "The Gambia": "GMB",
    "Georgia": "GEO", "Germany": "DEU", "Ghana": "GHA", "Greece": "GRC",
    "Guadeloupe": "GLP", "Guatemala": "GTM", "French Guiana": "GUF",
    "Guinea": "GIN", "Equatorial Guinea": "GNQ", "Guinea-Bissau": "GNB",
    "Guyana": "GUY", "Haiti": "HTI", "Honduras": "HND", "Hong Kong": "HKG",
    "Hungary": "HUN", "Iceland": "ISL", "India": "IND", "Indonesia": "IDN",
    "Iran": "IRN", "Iraq": "IRQ", "Ireland": "IRL", "Israel": "ISR",
    "Italy": "ITA", "Jamaica": "JAM", "Japan": "JPN", "Jordan": "JOR",
    "Kazakhstan": "KAZ", "Kenya": "KEN", "Kuwait": "KWT", "Kyrgyzstan": "KGZ",
    "Laos": "LAO", "Latvia": "LVA", "Lebanon": "LBN", "Lesotho": "LSO",
    "Liberia": "LBR", "Libya": "LBY", "Lithuania": "LTU", "Luxembourg": "LUX",
    "Madagascar": "MDG", "Malawi": "MWI", "Malaysia": "MYS", "Mali": "MLI",
    "Martinique": "MTQ", "Mauritania": "MRT", "Mexico": "MEX",
    "Moldova": "MDA", "Mongolia": "MNG", "Montenegro": "MNE",
    "Morocco": "MAR", "Mozambique": "MOZ", "Myanmar": "MMR", "Namibia": "NAM",
    "Nepal": "NPL", "Netherlands": "NLD", "New Zealand": "NZL",
    "Nicaragua": "NIC", "Niger": "NER", "Nigeria": "NGA",
    "North Macedonia": "MKD", "Norway": "NOR", "Oman": "OMN",
    "Pakistan": "PAK", "Panama": "PAN", "Papua New Guinea": "PNG",
    "Paraguay": "PRY", "Peru": "PER", "Philippines": "PHL", "Poland": "POL",
    "Portugal": "PRT", "Qatar": "QAT", "Republic of the Congo": "COG",
    "Romania": "ROU", "Russia": "RUS", "Rwanda": "RWA",
    "Saudi Arabia": "SAU", "Senegal": "SEN", "Serbia": "SRB",
    "Sierra Leone": "SLE", "Singapore": "SGP", "Slovakia": "SVK",
    "Slovenia": "SVN", "Somalia": "SOM", "South Africa": "ZAF",
    "South Korea": "KOR", "South Sudan": "SSD", "Spain": "ESP",
    "Sri Lanka": "LKA", "Sudan": "SDN", "Suriname": "SUR",
    "Sweden": "SWE", "Switzerland": "CHE", "Syria": "SYR",
    "Taiwan": "TWN", "Tajikistan": "TJK", "Tanzania": "TZA",
    "Thailand": "THA", "Timor-Leste": "TLS", "Togo": "TGO",
    "Trinidad and Tobago": "TTO", "Tunisia": "TUN", "Turkey": "TUR",
    "Turkmenistan": "TKM", "Uganda": "UGA", "Ukraine": "UKR",
    "United Arab Emirates": "ARE", "United Kingdom": "GBR",
    "United States": "USA", "Uruguay": "URY", "Uzbekistan": "UZB",
    "Venezuela": "VEN", "Vietnam": "VNM", "Western Sahara": "ESH",
    "Yemen": "YEM", "Zambia": "ZMB", "Zimbabwe": "ZWE",
    "Kosovo": "XKX", "Palestine": "PSE", "Somaliland": "SOM",
}

MARKET_MAP = {
    "USCA": "US & Canada",
    "LATAM": "Latin America",
    "Pacific Asia": "Pacific Asia",
    "Europe": "Europe",
    "Africa": "Africa",
}

STATUS_MAP = {
    "Late delivery": "Late delivery",
    "Advance shipping": "Early delivery",
    "Shipping on time": "On time",
    "Shipping canceled": "Canceled",
}

# Scheduled days = 0 uniquely identifies the "Same Day" service; it is a valid
# service-level definition rather than a missing value.
SAME_DAY_MODE = "Same Day"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    # Filename only: keeps the committed report portable across machines.
    report: dict = {"source_file": RAW.name}

    # ---------------------------------------------------------------- load
    df = pd.read_csv(RAW, encoding="latin-1")
    report["rows_raw"] = int(len(df))
    report["columns_raw"] = int(df.shape[1])
    report["encoding_applied"] = "latin-1 -> utf-8"

    # ------------------------------------------------------- normalisation
    df["Order Region"] = (
        df["Order Region"].astype(str).str.strip().str.replace(r"\s+", " ", regex=True)
    )
    df["Order Region"] = df["Order Region"].replace(REGION_MAP)
    df["Order Country"] = df["Order Country"].astype(str).str.strip().replace(COUNTRY_MAP)
    df["Country ISO3"] = df["Order Country"].map(ISO3_MAP)
    df["Market"] = df["Market"].astype(str).str.strip().replace(MARKET_MAP)
    df["Shipping Mode"] = df["Shipping Mode"].astype(str).str.strip()
    df["Delivery Status"] = df["Delivery Status"].astype(str).str.strip().replace(STATUS_MAP)
    df["Customer Segment"] = df["Customer Segment"].astype(str).str.strip()
    df["Order Status"] = df["Order Status"].astype(str).str.strip().str.upper()
    df["Type"] = df["Type"].astype(str).str.strip().str.upper()

    # Strip whitespace on all remaining object columns.
    for col in df.columns:
        if col == "Country ISO3":
            continue
        if df[col].dtype == "str" or df[col].dtype == object:
            df[col] = df[col].astype("string").str.strip()  # preserves NaN

    report["iso3_mapped_countries"] = int(df["Country ISO3"].notna().sum() and
                                          df.loc[df["Country ISO3"].notna(), "Order Country"].nunique())
    report["iso3_unmapped_countries"] = sorted(
        df.loc[df["Country ISO3"].isna(), "Order Country"].unique()
    )

    report["regions_relabelled"] = REGION_MAP
    report["regions"] = sorted(df["Order Region"].unique())
    report["markets"] = sorted(df["Market"].unique())
    report["countries_after_translation"] = int(df["Order Country"].nunique())

    # -------------------------------------------------------------- missing
    nulls = df.isna().sum()
    report["missing_before"] = {k: int(v) for k, v in nulls[nulls > 0].items()}
    df["Customer Lname"] = df["Customer Lname"].fillna("Unknown")
    df["Customer Zipcode"] = df["Customer Zipcode"].fillna(0).astype("int64")
    report["missing_after"] = {k: int(v) for k, v in df.isna().sum().items()
                               if df.isna().sum()[k] > 0}

    # ------------------------------------------------------ delivery gap
    real = df["Days for shipping (real)"]
    sched = df["Days for shipment (scheduled)"]

    # Validate shipping duration values: must be non-negative integers 0..6.
    report["invalid_real_days"] = int(((real < 0) | (real > 6)).sum())
    report["invalid_sched_days"] = int(((sched < 0) | (sched > 6)).sum())
    df = df[(real >= 0) & (real <= 6) & (sched >= 0) & (sched <= 6)].copy()

    df["Delivery Delay Gap"] = (
        df["Days for shipping (real)"] - df["Days for shipment (scheduled)"]
    ).astype(int)

    # ---------------------------------------------------- classify outcome
    gap = df["Delivery Delay Gap"]
    df["Delivery Class"] = np.select(
        [gap > 0, gap == 0, gap < 0],
        ["Delayed", "On-time", "Early"],
        default="Unknown",
    )

    # ------------------------------------------------------ consistency check
    # Cancelled shipments never reached the customer, so their gap value is not
    # meaningful for service-level measurement; they are quarantined.
    cancelled = df["Delivery Status"] == "Canceled"
    report["canceled_rows"] = int(cancelled.sum())
    report["canceled_excluded_from_kpis"] = True

    delivered = df[~cancelled].copy()
    report["rows_delivered"] = int(len(delivered))

    # Cross-check: Delivery Status must agree with the sign of the gap.
    mismatch = (
        ((delivered["Delivery Status"] == "Late delivery") & (delivered["Delivery Delay Gap"] <= 0))
        | ((delivered["Delivery Status"] == "On time") & (delivered["Delivery Delay Gap"] != 0))
        | ((delivered["Delivery Status"] == "Early delivery") & (delivered["Delivery Delay Gap"] >= 0))
    )
    report["status_vs_gap_mismatches"] = int(mismatch.sum())

    # Cross-check: late_delivery_risk must equal (Delivery Status == Late delivery)
    report["risk_flag_mismatches"] = int(
        (
            delivered["Late_delivery_risk"]
            != (delivered["Delivery Status"] == "Late delivery").astype(int)
        ).sum()
    )

    # ------------------------------------------------------------- dedupe
    report["exact_duplicate_rows"] = int(df.duplicated().sum())
    df = df.drop_duplicates().copy()

    # ------------------------------------------------------- SLA semantics
    # On-time = delivered at or before the scheduled duration (gap <= 0).
    df["On Time"] = (df["Delivery Delay Gap"] <= 0).astype(int)
    # Same-Day orders are scheduled for 0 days; flag them for transparency.
    report["same_day_rows"] = int((df["Shipping Mode"] == SAME_DAY_MODE).sum())
    report["zero_real_days_rows"] = int((df["Days for shipping (real)"] == 0).sum())

    # --------------------------------------------------------------- write
    df.to_csv(OUT_CSV, index=False, encoding="utf-8")
    # Compressed copy keeps the repository within GitHub's size limits while
    # the dashboard reads either file transparently.
    df.to_csv(OUT_GZ, index=False, encoding="utf-8", compression="gzip")
    report["rows_final"] = int(len(df))
    report["columns_final"] = int(df.shape[1])
    report["output_csv"] = str(OUT_CSV)
    report["output_csv_gz"] = str(OUT_GZ)
    report["duplicate_rows_removed"] = report["rows_raw"] - report["rows_final"]

    OUT_REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"Cleaned dataset written: {OUT_CSV}  ({len(df):,} rows x {df.shape[1]} cols)")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
