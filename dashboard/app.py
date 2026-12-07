
from pathlib import Path
from textwrap import dedent
from collections import Counter
from itertools import combinations
import html

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st


# ============================================================
# 1. CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="AMR-Insight | Research Intelligence",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="collapsed"
)

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "processed" / "amr_records.parquet"

# Biological luxury palette
BG = "#F5F4EC"
WHITE = "#FFFFFF"
INK = "#173A32"
GREEN = "#1B5A48"
TEAL = "#277C72"
SAGE = "#A9C5AE"
GOLD = "#C09A50"
RUST = "#B76F50"
MUTED = "#60736B"
LINE = "#DFE6DC"

PALETTE = [
    "#1B5A48",
    "#277C72",
    "#739C83",
    "#C09A50",
    "#B76F50",
    "#6D89A6",
    "#A68A60",
    "#8A779D",
    "#4B756B",
    "#C28D75"
]


# ============================================================
# 2. VISUAL DESIGN
# ============================================================

st.markdown(dedent("""
<style>
:root {
    --bg: #F5F4EC;
    --ink: #173A32;
    --green: #1B5A48;
    --teal: #277C72;
    --muted: #60736B;
    --line: #DFE6DC;
}

.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {
    background-color: #F5F4EC !important;
    color: #173A32 !important;
}

[data-testid="stHeader"] {
    background: rgba(245,244,236,0.96) !important;
}

.block-container {
    max-width: 1480px;
    padding-top: 1.35rem;
    padding-bottom: 3rem;
}

h1, h2, h3, h4 {
    color: #173A32 !important;
    font-family: Arial, sans-serif !important;
    letter-spacing: -0.4px;
}

h1, h2, h3 {
    font-weight: 750 !important;
}

[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li {
    color: #455B50 !important;
    line-height: 1.55;
}

[data-testid="stWidgetLabel"] p,
label {
    color: #173A32 !important;
    font-weight: 650 !important;
}

[data-testid="stCaptionContainer"] p {
    color: #60736B !important;
}

/* HERO */

.hero {
    position: relative;
    overflow: hidden;
    background: linear-gradient(
        112deg,
        #E5EFE5 0%,
        #F7F3E7 55%,
        #E5EFEB 100%
    );
    border: 1px solid #D3E1D5;
    border-radius: 21px;
    padding: 30px 35px;
    min-height: 210px;
    margin-bottom: 22px;
    box-shadow: 0 8px 25px rgba(23,58,50,0.055);
}

.hero-content {
    position: relative;
    z-index: 2;
    max-width: 760px;
}

.hero-kicker {
    color: #277C72;
    font-size: 0.72rem;
    font-weight: 800;
    letter-spacing: 2px;
    text-transform: uppercase;
}

.hero-title {
    color: #173A32;
    font-family: Georgia, serif;
    font-size: clamp(2.2rem, 4vw, 3.3rem);
    font-weight: 700;
    line-height: 1.15;
    margin: 10px 0 8px;
}

.hero-description {
    color: #536A5E;
    font-size: 0.94rem;
    max-width: 620px;
    margin: 0;
}

.hero-badges {
    display: flex;
    flex-wrap: wrap;
    gap: 9px;
    margin-top: 17px;
}

.hero-badge {
    background: rgba(255,255,255,0.86);
    border: 1px solid #D2E0D5;
    color: #315F4F;
    border-radius: 20px;
    padding: 6px 12px;
    font-size: 0.72rem;
    font-weight: 700;
}

.hero-orbit {
    position: absolute;
    right: 62px;
    top: 20px;
    width: 165px;
    height: 165px;
    border: 1px solid rgba(39,124,114,0.3);
    border-radius: 50%;
    pointer-events: none;
    animation: orbitPulse 5s ease-in-out infinite;
}

.hero-orbit:before,
.hero-orbit:after {
    content: "";
    position: absolute;
    border: 1px solid rgba(192,154,80,0.4);
    border-radius: 50%;
    inset: 19px;
}

.hero-orbit:after {
    inset: 43px;
    border-color: rgba(39,124,114,0.35);
}

.hero-star {
    position: absolute;
    right: 111px;
    top: 84px;
    color: #A78649;
    font-size: 28px;
    animation: starFloat 4s ease-in-out infinite;
    pointer-events: none;
}

@keyframes orbitPulse {
    0%, 100% {
        transform: scale(0.96);
        opacity: 0.5;
    }
    50% {
        transform: scale(1.07);
        opacity: 1;
    }
}

@keyframes starFloat {
    0%, 100% {
        transform: translateY(0);
    }
    50% {
        transform: translateY(-10px);
    }
}

/* SECTION HEADINGS */

.section-kicker {
    color: #A07B36;
    font-size: 0.7rem;
    font-weight: 800;
    letter-spacing: 1.7px;
    text-transform: uppercase;
    margin-bottom: 4px;
}

.section-description {
    color: #687D71;
    font-size: 0.84rem;
    margin-top: -7px;
    margin-bottom: 15px;
}

.section-divider {
    border-top: 1px solid #DDE5DC;
    margin: 21px 0;
}

/* FILTERS */

.filter-panel {
    background: #FFFFFF;
    border: 1px solid #DFE7DE;
    border-radius: 15px;
    padding: 15px 17px 5px;
    box-shadow: 0 4px 15px rgba(23,58,50,0.035);
}

div[data-baseweb="select"] > div {
    background: #FFFFFF !important;
    border: 1px solid #CFDCD1 !important;
    border-radius: 9px !important;
}

div[data-baseweb="select"] * {
    color: #173A32 !important;
}

[data-testid="stTextInput"] input {
    color: #173A32 !important;
    background: #FFFFFF !important;
    border: 1px solid #CFDCD1 !important;
}

/* KPI CARDS */

[data-testid="stMetric"] {
    background: #FFFFFF !important;
    border: 1px solid #DFE7DE !important;
    border-top: 3px solid #277C72 !important;
    border-radius: 14px !important;
    padding: 15px 17px !important;
    box-shadow: 0 5px 17px rgba(23,58,50,0.04);
}

[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] p {
    color: #60736B !important;
    font-size: 0.79rem !important;
    font-weight: 650 !important;
}

[data-testid="stMetricValue"],
[data-testid="stMetricValue"] div {
    color: #173A32 !important;
    font-weight: 800 !important;
}

/* LIVE INSIGHT CARDS */

.insight-card {
    background: linear-gradient(115deg, #173A32, #235E4C);
    border: 1px solid #2F705B;
    border-radius: 15px;
    padding: 17px 19px;
    min-height: 120px;
    transition: transform 0.25s ease, box-shadow 0.25s ease;
}

.insight-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 23px rgba(23,58,50,0.16);
}

.insight-label {
    color: #D3E4D6;
    font-size: 0.68rem;
    font-weight: 750;
    text-transform: uppercase;
    letter-spacing: 1px;
}

.insight-value {
    color: #FFFFFF;
    font-size: 1.13rem;
    font-weight: 800;
    margin: 9px 0 3px;
    overflow-wrap: anywhere;
}

.insight-detail {
    color: #DCE9DF;
    font-size: 0.76rem;
}

/* PLOTLY */

[data-testid="stPlotlyChart"] {
    background: #FFFFFF !important;
    border: 1px solid #E0E7DF !important;
    border-radius: 15px !important;
    padding: 5px !important;
    box-shadow: 0 5px 17px rgba(23,58,50,0.035);
}

/* Explicit SVG text contrast */
.js-plotly-plot .plotly .xtick text,
.js-plotly-plot .plotly .ytick text,
.js-plotly-plot .plotly .xtitle,
.js-plotly-plot .plotly .ytitle,
.js-plotly-plot .plotly .legendtext {
    fill: #40594C !important;
    color: #40594C !important;
}

.js-plotly-plot .plotly .gtitle {
    fill: #173A32 !important;
}

/* TABS: clear spacing and separate pill shapes */

[data-testid="stTabs"] [role="tablist"] {
    display: flex !important;
    flex-wrap: wrap !important;
    align-items: center !important;
    gap: 10px !important;
    background: #E9EEE6 !important;
    border: 1px solid #DFE7DE !important;
    border-radius: 14px !important;
    padding: 9px !important;
}

[data-testid="stTabs"] button[role="tab"] {
    color: #496357 !important;
    background: #FFFFFF !important;
    border: 1px solid #D6E1D6 !important;
    border-radius: 10px !important;
    padding: 10px 15px !important;
    margin: 0 !important;
    font-weight: 700 !important;
    white-space: nowrap !important;
    transition: all 0.2s ease;
}

[data-testid="stTabs"] button[role="tab"]:hover {
    background: #E5EFE5 !important;
    color: #173A32 !important;
    border-color: #A9C5AE !important;
}

[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
    background: #1B5A48 !important;
    color: #FFFFFF !important;
    border-color: #1B5A48 !important;
    box-shadow: 0 3px 9px rgba(23,58,50,0.13);
}

/* BUTTONS */

.stButton button,
.stDownloadButton button {
    background: #1B5A48 !important;
    color: #FFFFFF !important;
    border: 1px solid #1B5A48 !important;
    border-radius: 9px !important;
    font-weight: 700 !important;
}

.stButton button:hover,
.stDownloadButton button:hover {
    background: #277C72 !important;
    border-color: #277C72 !important;
}

/* TABLES AND EXPANDERS */

[data-testid="stDataFrame"] {
    border: 1px solid #DFE7DE;
    border-radius: 12px;
    overflow: hidden;
}

[data-testid="stExpander"] {
    background: #FFFFFF;
    border: 1px solid #DFE7DE;
    border-radius: 12px;
}

[data-testid="stExpander"] summary {
    color: #173A32 !important;
    font-weight: 700;
}

/* FOOTER */

.footer {
    text-align: center;
    color: #71847A;
    font-size: 0.75rem;
    line-height: 1.8;
    padding: 17px 0 5px;
}

@media (max-width: 850px) {
    .hero-orbit,
    .hero-star {
        opacity: 0.2;
        right: -30px;
    }

    .hero {
        padding: 23px 20px;
    }

    [data-testid="stTabs"] [role="tablist"] {
        gap: 6px !important;
    }
}
</style>
"""), unsafe_allow_html=True)


# ============================================================
# 3. LOAD DATA
# ============================================================

@st.cache_data(show_spinner="Loading MicroBIGG-E records...")
def load_data(path):

    data = pd.read_parquet(path)

    text_columns = [
        "target_data_id",
        "scientific_name",
        "element_symbol",
        "class",
        "biosample_acc",
        "geo_loc_name",
        "isolation_source",
        "host",
        "strain",
        "protein_acc",
        "collection_date"
    ]

    for col in text_columns:
        if col in data.columns:
            data[col] = (
                data[col]
                .astype("string")
                .str.strip()
                .replace("", pd.NA)
                .fillna("Unknown")
            )

    data["collection_year"] = pd.to_numeric(
        data["collection_year"],
        errors="coerce"
    ).astype("Int64")

    for col in ["pct_ref_coverage", "pct_ref_identity"]:
        if col in data.columns:
            data[col] = pd.to_numeric(
                data[col],
                errors="coerce"
            )

    duplicates = int(data.duplicated().sum())

    return data, duplicates


if not DATA_PATH.exists():
    st.error(f"Processed dataset not found: {DATA_PATH}")
    st.stop()

df, duplicate_count = load_data(str(DATA_PATH))


# ============================================================
# 4. REUSABLE FUNCTIONS
# ============================================================

def render_html(markup):
    """Render HTML without Markdown code-block interpretation."""
    cleaned = "\n".join(
        line.strip()
        for line in markup.splitlines()
        if line.strip()
    )

    st.markdown(
        cleaned,
        unsafe_allow_html=True
    )

def valid_values(series):

    values = series.astype("string").str.strip()

    invalid = values.str.lower().isin([
        "", "unknown", "none", "null", "nan", "<na>"
    ])

    mask = values.notna() & ~invalid.fillna(True)

    return values[mask]


def unique_count(series):
    return int(valid_values(series).nunique())


def valid_locations(series):

    values = valid_values(series)

    return values[
        ~values.str.lower().str.startswith("missing:")
    ]


def shorten_label(value, limit=25):

    value = str(value)

    if len(value) <= limit:
        return value

    return value[:limit - 1] + "…"


def chart_style(fig, height=360):

    fig.update_layout(
        template="plotly_white",
        height=height,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        margin=dict(l=25, r=28, t=58, b=42),
        font=dict(
            family="Arial, sans-serif",
            size=12,
            color="#263F35"
        ),
        title=dict(
            x=0.025,
            xanchor="left",
            font=dict(size=16, color="#173A32")
        ),
        colorway=PALETTE,
        legend=dict(
            font=dict(size=10, color="#40594C"),
            bgcolor="#FFFFFF"
        ),
        hoverlabel=dict(
            bgcolor="#173A32",
            bordercolor="#173A32",
            font=dict(color="#FFFFFF", size=12)
        )
    )

    fig.update_xaxes(
        showgrid=True,
        gridcolor="#E7EDE6",
        zeroline=False,
        tickfont=dict(size=11, color="#40594C"),
        title_font=dict(size=12, color="#29483A"),
        linecolor="#C9D7CA",
        automargin=True
    )

    fig.update_yaxes(
        showgrid=False,
        zeroline=False,
        tickfont=dict(size=10, color="#40594C"),
        title_font=dict(size=12, color="#29483A"),
        linecolor="#C9D7CA",
        automargin=True
    )

    return fig


def show_chart(fig, key):

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={
            "displayModeBar": True,
            "displaylogo": False,
            "scrollZoom": True,
            "modeBarButtonsToRemove": [
                "lasso2d", "select2d"
            ]
        },
        key=key
    )



def insight_card(label, value, detail):

    markup = f"""
    <div class="insight-card">
    <div class="insight-label">{html.escape(str(label))}</div>
    <div class="insight-value">{html.escape(str(value))}</div>
    <div class="insight-detail">{html.escape(str(detail))}</div>
    </div>
    """

    render_html(markup)



def missing_mask(series):

    values = series.astype("string").str.strip()

    return (
        values.isna()
        | values.str.lower().isin([
            "", "unknown", "none", "null", "nan", "<na>"
        ]).fillna(True)
    ).fillna(True)


# ============================================================
# 5. HERO HEADER
# ============================================================

hero_html = """
<div class="hero">
    <div class="hero-content">
        <div class="hero-kicker">
            NCBI PATHOGEN DETECTION · RESEARCH INTELLIGENCE
        </div>

        <div class="hero-title">
            🧬 AMR-Insight
        </div>

        <p class="hero-description">
            Explore antimicrobial resistance gene-detection records,
            bacterial species, resistance classes and genomic patterns
            through interactive analytics.
        </p>

        <div class="hero-badges">
            <span class="hero-badge">MicroBIGG-E</span>
            <span class="hero-badge">Big Data Analytics</span>
            <span class="hero-badge">Spark · HDFS · Hive</span>
        </div>
    </div>

    <div class="hero-orbit"></div>
    <div class="hero-star">✧</div>
</div>
"""

render_html(hero_html)



# ============================================================
# 6. FILTERS
# ============================================================

st.markdown(
    '<div class="section-kicker">CONTROL CENTRE</div>',
    unsafe_allow_html=True
)

st.markdown("### Explore the dataset")

st.markdown(
    '<p class="section-description">'
    'Select a year, organism, resistance class or AMR gene. '
    'Your analytical views will update automatically.'
    '</p>',
    unsafe_allow_html=True
)

years = sorted(
    int(y) for y in df["collection_year"].dropna().unique()
)

species_options = ["All species"] + sorted(
    valid_values(df["scientific_name"]).unique().tolist()
)

class_options = ["All classes"] + sorted(
    valid_values(df["class"]).unique().tolist()
)

gene_options = ["All genes"] + sorted(
    valid_values(df["element_symbol"]).unique().tolist()
)

with st.container(border=True):

    f1, f2, f3, f4 = st.columns(4)

    with f1:
        selected_year = st.selectbox(
            "Collection year",
            ["All years", "Missing year"] + years,
            key="amr_year_filter"
        )

    with f2:
        selected_species = st.selectbox(
            "Bacterial species",
            species_options,
            key="amr_species_filter"
        )

    with f3:
        selected_class = st.selectbox(
            "Resistance class",
            class_options,
            key="amr_class_filter"
        )

    with f4:
        selected_gene = st.selectbox(
            "AMR gene",
            gene_options,
            key="amr_gene_filter"
        )


# ============================================================
# 7. APPLY FILTERS
# ============================================================

filtered = df.copy()

if selected_year == "Missing year":

    filtered = filtered[
        filtered["collection_year"].isna()
    ]

elif selected_year != "All years":

    filtered = filtered[
        filtered["collection_year"] == selected_year
    ]

if selected_species != "All species":

    filtered = filtered[
        filtered["scientific_name"] == selected_species
    ]

if selected_class != "All classes":

    filtered = filtered[
        filtered["class"] == selected_class
    ]

if selected_gene != "All genes":

    filtered = filtered[
        filtered["element_symbol"] == selected_gene
    ]

if filtered.empty:

    st.warning("No records match the selected filters.")
    st.stop()


# ============================================================
# 8. FILTER-RESPONSIVE RESEARCH INSIGHTS
# ============================================================

top_gene = valid_values(
    filtered["element_symbol"]
).value_counts()

top_species = valid_values(
    filtered["scientific_name"]
).value_counts()

top_class = valid_values(
    filtered["class"]
).value_counts()

live_gene = top_gene.index[0] if not top_gene.empty else "N/A"
live_species = top_species.index[0] if not top_species.empty else "N/A"
live_class = top_class.index[0] if not top_class.empty else "N/A"

st.markdown(
    '<div class="section-kicker">LIVE INTERPRETATION</div>',
    unsafe_allow_html=True
)

st.markdown("### What is happening in this view?")

i1, i2, i3 = st.columns(3, gap="medium")

with i1:
    insight_card(
        "Most detected gene",
        live_gene,
        f"{int(top_gene.iloc[0]):,} detection records"
        if not top_gene.empty else "No gene records"
    )

with i2:
    insight_card(
        "Leading bacterial species",
        live_species,
        f"{int(top_species.iloc[0]):,} detection records"
        if not top_species.empty else "No species records"
    )

with i3:
    insight_card(
        "Leading resistance class",
        live_class,
        f"{int(top_class.iloc[0]):,} detection records"
        if not top_class.empty else "No class records"
    )

st.markdown(
    "<div class='section-divider'></div>",
    unsafe_allow_html=True
)


# ============================================================
# 9. MAIN NAVIGATION
# ============================================================

overview_tab, pattern_tab, timeline_tab, gene_tab, explorer_tab, quality_tab = st.tabs([
    "◈  Overview",
    "✣  Pattern Lab",
    "▶  Timeline",
    "🧬  Gene Spotlight",
    "⌕  Record Explorer",
    "◎  Data Quality"
])


# ============================================================
# TAB 1 — OVERVIEW
# ============================================================

with overview_tab:

    st.markdown("### Dataset at a glance")

    k1, k2, k3, k4 = st.columns(4)

    k1.metric("Detection records", f"{len(filtered):,}")
    k2.metric("Unique BioSamples", f"{unique_count(filtered['biosample_acc']):,}")
    k3.metric("Bacterial species", f"{unique_count(filtered['scientific_name']):,}")
    k4.metric("AMR genes", f"{unique_count(filtered['element_symbol']):,}")

    st.caption(
        f"Showing {len(filtered):,} of {len(df):,} detection records."
    )

    st.markdown(
        "<div class='section-divider'></div>",
        unsafe_allow_html=True
    )

    # Gene ranking and class distribution
    left, right = st.columns(2, gap="large")

    with left:

        st.markdown("#### Gene detection ranking")

        gene_data = (
            valid_values(filtered["element_symbol"])
            .value_counts()
            .head(12)
            .sort_values()
            .reset_index()
        )

        gene_data.columns = ["Gene", "Records"]

        fig = px.bar(
            gene_data,
            x="Records",
            y="Gene",
            orientation="h",
            text="Records",
            color_discrete_sequence=[TEAL],
            title="Top 12 detected AMR genes"
        )

        fig.update_traces(
            textposition="outside",
            cliponaxis=False,
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Detection records: %{x:,}"
                "<extra></extra>"
            )
        )

        fig = chart_style(fig, 390)
        fig.update_layout(
            showlegend=False,
            margin=dict(l=20, r=38, t=60, b=40)
        )
        fig.update_xaxes(title_text="Detection records")
        fig.update_yaxes(title_text=None)

        show_chart(fig, "overview_genes")

    with right:

        st.markdown("#### Resistance-class composition")

        class_data = (
            valid_values(filtered["class"])
            .value_counts()
            .head(8)
            .reset_index()
        )

        class_data.columns = ["Class", "Records"]

        fig = px.pie(
            class_data,
            names="Class",
            values="Records",
            hole=0.55,
            color_discrete_sequence=PALETTE,
            title="Leading AMR resistance classes"
        )

        fig.update_traces(
            textposition="inside",
            textinfo="percent",
            textfont=dict(color="#FFFFFF", size=11),
            hovertemplate=(
                "<b>%{label}</b><br>"
                "Detection records: %{value:,}<br>"
                "Share of displayed classes: %{percent}"
                "<extra></extra>"
            )
        )

        fig = chart_style(fig, 390)
        fig.update_layout(
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=-0.22,
                xanchor="center",
                x=0.5,
                font=dict(size=10, color="#40594C")
            ),
            margin=dict(l=15, r=15, t=60, b=65)
        )

        show_chart(fig, "overview_classes")

    st.markdown(
        "<div class='section-divider'></div>",
        unsafe_allow_html=True
    )

    # Species and locations
    left, right = st.columns(2, gap="large")

    with left:

        st.markdown("#### Organism distribution")

        species_data = (
            valid_values(filtered["scientific_name"])
            .value_counts()
            .head(10)
            .reset_index()
        )

        species_data.columns = ["Species", "Records"]
        species_data["Display"] = species_data["Species"].apply(
            lambda x: shorten_label(x, 27)
        )

        species_data = species_data.sort_values("Records")

        fig = px.bar(
            species_data,
            x="Records",
            y="Display",
            orientation="h",
            custom_data=["Species"],
            color_discrete_sequence=[GREEN],
            title="Top 10 bacterial species"
        )

        fig.update_traces(
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "Detection records: %{x:,}"
                "<extra></extra>"
            )
        )

        fig = chart_style(fig, 400)
        fig.update_layout(
            showlegend=False,
            margin=dict(l=18, r=25, t=60, b=40)
        )
        fig.update_xaxes(title_text="Detection records")
        fig.update_yaxes(title_text=None)

        show_chart(fig, "overview_species")

    with right:

        st.markdown("#### Reported collection locations")

        location_data = (
            valid_locations(filtered["geo_loc_name"])
            .value_counts()
            .head(10)
            .reset_index()
        )

        location_data.columns = ["Location", "Records"]
        location_data["Display"] = location_data["Location"].apply(
            lambda x: shorten_label(x, 25)
        )

        location_data = location_data.sort_values("Records")

        if not location_data.empty:

            fig = px.bar(
                location_data,
                x="Records",
                y="Display",
                orientation="h",
                custom_data=["Location"],
                color_discrete_sequence=[GOLD],
                title="Top reported locations"
            )

            fig.update_traces(
                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>"
                    "Detection records: %{x:,}"
                    "<extra></extra>"
                )
            )

            fig = chart_style(fig, 400)
            fig.update_layout(
                showlegend=False,
                margin=dict(l=18, r=25, t=60, b=40)
            )
            fig.update_xaxes(title_text="Detection records")
            fig.update_yaxes(title_text=None)

            show_chart(fig, "overview_locations")

        else:
            st.info("No usable location values in this selection.")

    st.markdown(
        "<div class='section-divider'></div>",
        unsafe_allow_html=True
    )

    # Collection year
    st.markdown("#### Collection-year profile")

    st.caption(
        "Showing 2000–2025 for readability. "
        "Other collection years remain available in the source dataset."
    )

    year_data = filtered.dropna(
        subset=["collection_year"]
    ).copy()

    year_data = year_data[
        year_data["collection_year"].between(2000, 2025)
    ]

    year_data = (
        year_data.groupby("collection_year")
        .size()
        .reset_index(name="Records")
        .sort_values("collection_year")
    )

    if not year_data.empty:

        fig = px.area(
            year_data,
            x="collection_year",
            y="Records",
            markers=True,
            color_discrete_sequence=[TEAL],
            title="Detection records by collection year"
        )

        fig.update_traces(
            line=dict(width=3, color=TEAL),
            fill="tozeroy",
            hovertemplate=(
                "<b>Year %{x}</b><br>"
                "Detection records: %{y:,}"
                "<extra></extra>"
            )
        )

        fig = chart_style(fig, 340)
        fig.update_layout(showlegend=False)
        fig.update_xaxes(title_text="Collection year")
        fig.update_yaxes(title_text="Detection records")

        show_chart(fig, "overview_years")

    else:
        st.info("No valid year records in this selection.")


# ============================================================
# TAB 2 — PATTERN LAB
# ============================================================

with pattern_tab:

    st.markdown("### Pattern Lab")

    st.markdown(
        '<p class="section-description">'
        'Explore relationships between bacterial species, resistance '
        'classes and shared AMR gene detections.'
        '</p>',
        unsafe_allow_html=True
    )

    # Species versus class matrix
    st.markdown("#### Species × resistance-class matrix")

    matrix_source = filtered[
        (filtered["scientific_name"] != "Unknown")
        & (filtered["class"] != "Unknown")
    ]

    top_species = (
        matrix_source["scientific_name"]
        .value_counts()
        .head(9)
        .index
    )

    top_classes = (
        matrix_source["class"]
        .value_counts()
        .head(9)
        .index
    )

    matrix_source = matrix_source[
        matrix_source["scientific_name"].isin(top_species)
        & matrix_source["class"].isin(top_classes)
    ]

    matrix = pd.crosstab(
        matrix_source["scientific_name"],
        matrix_source["class"]
    )

    if not matrix.empty:

        display_species = [
            shorten_label(x, 27)
            for x in matrix.index
        ]

        fig = px.imshow(
            matrix.to_numpy(),
            x=matrix.columns.tolist(),
            y=display_species,
            text_auto=True,
            aspect="auto",
            color_continuous_scale=[
                "#F5F4EC",
                "#A9C5AE",
                "#277C72",
                "#173A32"
            ],
            title="Detection records by species and AMR class",
            labels={
                "x": "AMR resistance class",
                "y": "Bacterial species",
                "color": "Records"
            }
        )

        fig.update_layout(
            template="plotly_white",
            height=470,
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            margin=dict(l=20, r=20, t=65, b=90),
            font=dict(color="#40594C", size=10),
            coloraxis_colorbar=dict(
                tickfont=dict(color="#40594C"),
                title_font=dict(color="#29483A")
            )
        )

        fig.update_xaxes(
            tickfont=dict(color="#40594C", size=10),
            tickangle=-35,
            title_font=dict(color="#29483A")
        )

        fig.update_yaxes(
            tickfont=dict(color="#40594C", size=10),
            title_text=None
        )

        show_chart(fig, "species_class_heatmap")

    else:
        st.info("Not enough combinations for this matrix.")

    st.markdown(
        "<div class='section-divider'></div>",
        unsafe_allow_html=True
    )

    # Gene co-occurrence
    st.markdown("#### Gene co-occurrence matrix")

    st.caption(
        "Cells show the number of BioSamples in which both genes "
        "were detected. Diagonal cells show individual-gene BioSamples."
    )

    co_data = filtered[
        (filtered["element_symbol"] != "Unknown")
        & (filtered["biosample_acc"] != "Unknown")
    ]

    top_genes = (
        co_data["element_symbol"]
        .value_counts()
        .head(10)
        .index
        .tolist()
    )

    if len(top_genes) >= 2:

        gene_index = {
            gene: index
            for index, gene in enumerate(top_genes)
        }

        co_matrix = np.zeros(
            (len(top_genes), len(top_genes)),
            dtype=int
        )

        per_sample = (
            co_data.groupby("biosample_acc")["element_symbol"]
            .agg(lambda x: set(x))
        )

        for genes in per_sample:

            present = sorted(
                set(genes).intersection(gene_index.keys()),
                key=lambda g: gene_index[g]
            )

            for gene in present:
                i = gene_index[gene]
                co_matrix[i, i] += 1

            for gene_a, gene_b in combinations(present, 2):
                i = gene_index[gene_a]
                j = gene_index[gene_b]
                co_matrix[i, j] += 1
                co_matrix[j, i] += 1

        display_genes = [
            shorten_label(g, 17)
            for g in top_genes
        ]

        fig = px.imshow(
            co_matrix,
            x=display_genes,
            y=display_genes,
            text_auto=True,
            aspect="auto",
            color_continuous_scale=[
                "#F5F4EC",
                "#B9CFB8",
                "#277C72",
                "#173A32"
            ],
            title="Shared BioSamples across leading AMR genes",
            labels={
                "x": "AMR gene",
                "y": "AMR gene",
                "color": "Shared BioSamples"
            }
        )

        fig.update_layout(
            template="plotly_white",
            height=480,
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            margin=dict(l=20, r=20, t=60, b=80),
            font=dict(color="#40594C", size=10)
        )

        fig.update_xaxes(
            tickfont=dict(color="#40594C", size=10),
            tickangle=-35,
            title_text=None
        )

        fig.update_yaxes(
            tickfont=dict(color="#40594C", size=10),
            title_text=None
        )

        show_chart(fig, "gene_cooccurrence_matrix")

    else:
        st.info("At least two genes are required.")

    st.markdown(
        "<div class='section-divider'></div>",
        unsafe_allow_html=True
    )

    # Interactive partner explorer
    st.markdown("#### Gene partner explorer")

    if top_genes:

        compare_gene = st.selectbox(
            "Choose an AMR gene",
            top_genes,
            key="pattern_gene_compare"
        )

        selected_records = co_data[
            co_data["element_symbol"] == compare_gene
        ]

        selected_samples = set(
            valid_values(selected_records["biosample_acc"])
        )

        partners = co_data[
            co_data["biosample_acc"].isin(selected_samples)
            & (co_data["element_symbol"] != compare_gene)
        ]

        partner_data = (
            partners.groupby("element_symbol")["biosample_acc"]
            .nunique()
            .sort_values(ascending=False)
            .head(10)
            .reset_index()
        )

        partner_data.columns = [
            "Partner gene",
            "Shared BioSamples"
        ]

        if not partner_data.empty:

            fig = px.bar(
                partner_data.sort_values("Shared BioSamples"),
                x="Shared BioSamples",
                y="Partner gene",
                orientation="h",
                color_discrete_sequence=[GOLD],
                title=f"Genes detected alongside {compare_gene}"
            )

            fig = chart_style(fig, 350)
            fig.update_xaxes(title_text="Shared BioSamples")
            fig.update_yaxes(title_text=None)
            fig.update_layout(showlegend=False)

            show_chart(fig, "gene_partner_chart")

        else:
            st.info("No partner genes found.")

    else:
        st.info("No genes available for comparison.")


# ============================================================
# TAB 3 — ANIMATED TIMELINE
# ============================================================

with timeline_tab:

    st.markdown("### AMR timeline replay")

    st.markdown(
        '<p class="section-description">'
        'Press Play or use the year slider to explore changes '
        'in resistance-class detection records.'
        '</p>',
        unsafe_allow_html=True
    )

    if selected_year != "All years":

        st.warning(
            "Select All years in the Collection year filter "
            "to use the full timeline."
        )

    else:

        timeline = filtered.dropna(
            subset=["collection_year"]
        ).copy()

        timeline = timeline[
            timeline["collection_year"].between(2018, 2025)
            & (timeline["class"] != "Unknown")
        ]

        if timeline.empty:

            st.info("No records available for the timeline.")

        else:

            timeline["year_label"] = (
                timeline["collection_year"]
                .astype(int)
                .astype(str)
            )

            timeline_classes = (
                timeline["class"]
                .value_counts()
                .head(8)
                .index
                .tolist()
            )

            timeline = timeline[
                timeline["class"].isin(timeline_classes)
            ]

            animated = (
                timeline.groupby(["year_label", "class"])
                .size()
                .reset_index(name="Records")
            )

            year_order = sorted(
                animated["year_label"].unique(),
                key=int
            )

            y_max = int(animated["Records"].max()) * 1.2

            fig = px.bar(
                animated,
                x="class",
                y="Records",
                color="class",
                animation_frame="year_label",
                animation_group="class",
                category_orders={
                    "year_label": year_order,
                    "class": timeline_classes
                },
                color_discrete_sequence=PALETTE,
                range_y=[0, y_max],
                title="Year-by-year AMR resistance-class detections",
                labels={
                    "class": "Resistance class",
                    "Records": "Detection records"
                }
            )

            fig.update_layout(
                template="plotly_white",
                height=540,
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#FFFFFF",
                margin=dict(l=20, r=20, t=65, b=90),
                font=dict(color="#40594C", size=11),
                showlegend=False,
                hoverlabel=dict(
                    bgcolor="#173A32",
                    font=dict(color="#FFFFFF")
                )
            )

            fig.update_traces(
                hovertemplate=(
                    "<b>%{x}</b><br>"
                    "Detection records: %{y:,}"
                    "<extra></extra>"
                )
            )

            fig.update_xaxes(
                tickfont=dict(color="#40594C", size=10),
                tickangle=-30,
                title_text="Resistance class"
            )

            fig.update_yaxes(
                tickfont=dict(color="#40594C", size=11),
                title_text="Detection records",
                gridcolor="#E7EDE6"
            )

            show_chart(fig, "animated_amr_timeline")

            st.caption(
                "Use the Play/Pause button and year slider "
                "provided by Plotly to control the animation."
            )

            yearly_summary = (
                timeline.groupby("year_label")
                .agg(
                    Detection_Records=("target_data_id", "size"),
                    Unique_BioSamples=("biosample_acc", "nunique"),
                    Resistance_Classes=("class", "nunique")
                )
                .reset_index()
                .rename(
                    columns={"year_label": "Collection year"}
                )
                .sort_values("Collection year")
            )

            st.markdown("#### Year-by-year summary")

            st.dataframe(
                yearly_summary,
                use_container_width=True,
                hide_index=True
            )


# ============================================================
# TAB 4 — GENE SPOTLIGHT
# ============================================================

with gene_tab:

    st.markdown("### Gene spotlight")

    st.markdown(
        '<p class="section-description">'
        'Explore one AMR gene, its associated bacterial species, '
        'resistance classes and reference-matching information.'
        '</p>',
        unsafe_allow_html=True
    )

    if selected_gene != "All genes":

        spotlight_options = [selected_gene]

    else:

        spotlight_options = (
            filtered["element_symbol"]
            .value_counts()
            .head(40)
            .index
            .tolist()
        )

        spotlight_options = [
            g for g in spotlight_options
            if g != "Unknown"
        ]

    if not spotlight_options:

        st.info("No genes available.")

    else:

        spotlight_gene = st.selectbox(
            "Select an AMR gene",
            spotlight_options,
            key="spotlight_gene"
        )

        spotlight = filtered[
            filtered["element_symbol"] == spotlight_gene
        ].copy()

        identity = spotlight["pct_ref_identity"].median()
        coverage = spotlight["pct_ref_coverage"].median()

        a, b, c, d = st.columns(4)

        a.metric(
            "Detection records",
            f"{len(spotlight):,}"
        )

        b.metric(
            "Unique BioSamples",
            f"{unique_count(spotlight['biosample_acc']):,}"
        )

        c.metric(
            "Median identity",
            f"{identity:.1f}%" if pd.notna(identity) else "N/A"
        )

        d.metric(
            "Median coverage",
            f"{coverage:.1f}%" if pd.notna(coverage) else "N/A"
        )

        st.divider()

        left, right = st.columns(2, gap="large")

        with left:

            species_data = (
                valid_values(spotlight["scientific_name"])
                .value_counts()
                .head(10)
                .reset_index()
            )

            species_data.columns = ["Species", "Records"]

            species_data["Display"] = (
                species_data["Species"].apply(
                    lambda x: shorten_label(x, 26)
                )
            )

            species_data = species_data.sort_values("Records")

            fig = px.bar(
                species_data,
                x="Records",
                y="Display",
                orientation="h",
                custom_data=["Species"],
                color_discrete_sequence=[TEAL],
                title=f"Species associated with {spotlight_gene}"
            )

            fig.update_traces(
                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>"
                    "Detection records: %{x:,}"
                    "<extra></extra>"
                )
            )

            fig = chart_style(fig, 380)
            fig.update_xaxes(title_text="Detection records")
            fig.update_yaxes(title_text=None)
            fig.update_layout(showlegend=False)

            show_chart(fig, "spotlight_species")

        with right:

            class_data = (
                valid_values(spotlight["class"])
                .value_counts()
                .reset_index()
            )

            class_data.columns = ["Class", "Records"]

            fig = px.pie(
                class_data,
                names="Class",
                values="Records",
                hole=0.52,
                color_discrete_sequence=PALETTE,
                title="Resistance-class annotations"
            )

            fig.update_traces(
                textposition="inside",
                textinfo="percent",
                textfont=dict(color="#FFFFFF", size=11)
            )

            fig = chart_style(fig, 380)

            show_chart(fig, "spotlight_classes")

        st.divider()

        st.markdown("#### Reference identity and coverage")

        reference_data = spotlight.dropna(
            subset=["pct_ref_identity", "pct_ref_coverage"]
        )

        if not reference_data.empty:

            fig = px.scatter(
                reference_data,
                x="pct_ref_coverage",
                y="pct_ref_identity",
                color="class",
                hover_data=[
                    "scientific_name",
                    "biosample_acc",
                    "target_data_id"
                ],
                color_discrete_sequence=PALETTE,
                title="Reference coverage versus identity",
                labels={
                    "pct_ref_coverage": "Reference coverage (%)",
                    "pct_ref_identity": "Reference identity (%)",
                    "class": "AMR class"
                }
            )

            fig.update_traces(
                marker=dict(size=8, opacity=0.68)
            )

            fig = chart_style(fig, 420)
            fig.update_xaxes(title_text="Reference coverage (%)")
            fig.update_yaxes(title_text="Reference identity (%)")

            show_chart(fig, "spotlight_identity_coverage")

        else:

            st.info("Reference identity/coverage values are unavailable.")

        with st.expander("How to interpret this gene profile"):

            st.markdown("""
- Detection records count records in the current dataset selection.
- Unique BioSamples count distinct sample accessions.
- Reference identity measures sequence similarity to the reference.
- Reference coverage measures the portion of the reference covered.
- These measures do not establish clinical susceptibility or
  confirmed resistance in an individual patient.
""")


# ============================================================
# TAB 5 — RECORD EXPLORER
# ============================================================

with explorer_tab:

    st.markdown("### Detection record explorer")

    st.markdown(
        '<p class="section-description">'
        'Search, inspect and download records matching your filters.'
        '</p>',
        unsafe_allow_html=True
    )

    c1, c2 = st.columns([1, 2])

    with c1:

        search_field = st.selectbox(
            "Search field",
            [
                "All fields",
                "AMR gene",
                "Bacterial species",
                "BioSample",
                "Resistance class"
            ]
        )

    with c2:

        query = st.text_input(
            "Search",
            placeholder="Enter a gene, species, accession or class..."
        )

    explorer = filtered.copy()

    field_map = {
        "AMR gene": ["element_symbol"],
        "Bacterial species": ["scientific_name"],
        "BioSample": ["biosample_acc"],
        "Resistance class": ["class"]
    }

    if query.strip():

        if search_field == "All fields":

            search_columns = [
                "element_symbol",
                "scientific_name",
                "biosample_acc",
                "class",
                "target_data_id",
                "geo_loc_name"
            ]

        else:

            search_columns = field_map[search_field]

        mask = pd.Series(False, index=explorer.index)

        for col in search_columns:

            mask |= explorer[col].astype("string").str.contains(
                query.strip(),
                case=False,
                na=False,
                regex=False
            )

        explorer = explorer[mask]

    st.metric(
        "Matching records",
        f"{len(explorer):,}"
    )

    display_columns = [
        "target_data_id",
        "scientific_name",
        "element_symbol",
        "class",
        "biosample_acc",
        "geo_loc_name",
        "collection_date",
        "collection_year",
        "pct_ref_coverage",
        "pct_ref_identity"
    ]

    display_columns = [
        c for c in display_columns
        if c in explorer.columns
    ]

    preview_size = st.selectbox(
        "Preview rows",
        [25, 50, 100, 250],
        index=1
    )

    st.dataframe(
        explorer[display_columns].head(preview_size),
        use_container_width=True,
        height=460,
        hide_index=True
    )

    csv_bytes = explorer[
        display_columns
    ].to_csv(index=False).encode("utf-8")

    st.download_button(
        "⬇ Download matching records",
        data=csv_bytes,
        file_name="amr_insight_records.csv",
        mime="text/csv"
    )

    st.caption(
        "The preview is limited to the selected number of rows. "
        "The download contains all matching records."
    )


# ============================================================
# TAB 6 — DATA QUALITY AND RESEARCH NOTES
# ============================================================

with quality_tab:

    st.markdown("### Data quality and methodology")

    missing_years = int(
        df["collection_year"].isna().sum()
    )

    withheld_locations = int(
        df["geo_loc_name"]
        .astype("string")
        .str.lower()
        .str.startswith("missing:", na=False)
        .sum()
    )

    q1, q2, q3, q4 = st.columns(4)

    q1.metric("Source records", f"{len(df):,}")
    q2.metric("Exact duplicates", f"{duplicate_count:,}")
    q3.metric("Missing collection years", f"{missing_years:,}")
    q4.metric("Withheld locations", f"{withheld_locations:,}")

    st.divider()

    st.markdown("#### Field completeness")

    check_columns = [
        "protein_acc",
        "biosample_acc",
        "geo_loc_name",
        "isolation_source",
        "epi_type",
        "host",
        "strain",
        "serovar",
        "collection_date"
    ]

    quality_rows = []

    for col in check_columns:

        if col not in df.columns:
            continue

        missing = missing_mask(df[col])

        if col == "geo_loc_name":

            missing |= (
                df[col]
                .astype("string")
                .str.lower()
                .str.startswith("missing:", na=False)
            )

        missing_count = int(missing.sum())

        quality_rows.append({
            "Field": col,
            "Missing / withheld": missing_count,
            "Completeness (%)": round(
                (len(df) - missing_count) * 100 / len(df),
                2
            )
        })

    quality_table = pd.DataFrame(quality_rows)

    fig = px.bar(
        quality_table.sort_values("Missing / withheld"),
        x="Missing / withheld",
        y="Field",
        orientation="h",
        color_discrete_sequence=[RUST],
        title="Missing and withheld values by field"
    )

    fig = chart_style(fig, 410)
    fig.update_xaxes(title_text="Number of records")
    fig.update_yaxes(title_text=None)
    fig.update_layout(showlegend=False)

    show_chart(fig, "quality_missingness")

    st.dataframe(
        quality_table.sort_values(
            "Missing / withheld",
            ascending=False
        ),
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    st.markdown("#### Big Data processing architecture")

    architecture = pd.DataFrame([
        ["01", "NCBI MicroBIGG-E", "AMR detection-record source"],
        ["02", "Spark DataFrame", "Cleaning and transformation"],
        ["03", "Spark RDD MapReduce", "Gene and species aggregation"],
        ["04", "Spark SQL", "Structured analytical queries"],
        ["05", "HDFS", "Parquet data storage"],
        ["06", "Apache Hive", "SQL analytics and external table"],
        ["07", "Hive partitioning", "Year-based partition pruning"],
        ["08", "Streamlit + Plotly", "Interactive visual analytics"]
    ], columns=["Stage", "Technology", "Purpose"])

    st.dataframe(
        architecture,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    st.markdown("#### Research interpretation")

    st.info("""
**Source:** NCBI Pathogen Detection — MicroBIGG-E.

- The selected dataset contains 135,000 AMR gene-detection records.
- Detection records are not equivalent to unique bacterial isolates.
- The source extract contains 32,425 unique BioSamples.
- The 135,000 records were selected in identifier order, not randomly.
- Location placeholders are withheld or unavailable information.
- Collection-year counts describe the extracted records, not global
  AMR prevalence or representative population trends.
- The separate Spark RDD analysis excludes 64 exact duplicate rows.
- This dashboard reads local Parquet. HDFS and Hive are implemented
  separately as storage and query components.
""")

    with st.expander("Metric definitions"):

        metric_guide = pd.DataFrame([
            ["Detection records", "Number of AMR gene-detection records"],
            ["Unique BioSamples", "Distinct sample accessions"],
            ["Bacterial species", "Distinct scientific names"],
            ["AMR genes", "Distinct detected gene symbols"],
            ["Reference identity", "Sequence identity percentage"],
            ["Reference coverage", "Reference coverage percentage"],
            ["Co-occurrence", "BioSamples containing both genes"]
        ], columns=["Metric", "Meaning"])

        st.dataframe(
            metric_guide,
            use_container_width=True,
            hide_index=True
        )


# ============================================================
# 10. FOOTER
# ============================================================

footer_html = """
<div class="section-divider"></div>

<div class="footer">
    AMR-INSIGHT · BIOLOGICAL RESEARCH INTELLIGENCE
    <br>
    MSc Data Science & AI · Big Data Systems Project
    <br>
    Data source: NCBI Pathogen Detection — MicroBIGG-E
</div>
"""

render_html(footer_html)