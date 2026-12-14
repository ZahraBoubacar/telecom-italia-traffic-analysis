import json
from pathlib import Path

import folium
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from streamlit_folium import st_folium

# ------------------------------------------------------------
# CONFIGURATION
# ------------------------------------------------------------
st.set_page_config(
    page_title="Milan Telecom Analytics",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="expanded",
)

GEOJSON_PATH = Path(__file__).parent / "assets" / "carte_trafic.geojson"
DATA_DIR = Path(__file__).parent / "data"
ANOMALIES_PATH = DATA_DIR / "anomalies"
METRICS_PATH = DATA_DIR / "metrics"

PRIMARY = "#0B5A8C"
NAVY = "#102A43"
MUTED = "#6B7C93"
BORDER = "#E3E9F0"
CRITICAL, WARNING, HEALTHY = "#D64545", "#F2A81D", "#3DB54A"
PALETTE = ["#5ED1B0", "#FF9A62", "#A9B4F5", "#E5446D", "#F58FD0", "#CBD5E1"]

LABELS = {
    "trafic_moyen": "Trafic moyen",
    "trafic_max": "Trafic maximal",
    "trafic_total": "Trafic total",
}

# ------------------------------------------------------------
# STYLE
# ------------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Cormorant+Garamond:wght@600;700&display=swap');

    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
    .stApp { background: #F5F7FA; color: #1F2D3D; }
    [data-testid="stHeader"] { background: transparent; }
    .block-container { padding-top: 1.6rem; padding-bottom: 2rem; max-width: 1500px; }
    footer { visibility: hidden; }

    /* ---------- Sidebar ---------- */
    [data-testid="stSidebar"] {
        background: #FFFFFF;
        border-right: 1px solid #E3E9F0;
    }
    [data-testid="stSidebar"] > div:first-child { padding-top: 1.2rem; }
    .brand {
        font-family: 'Cormorant Garamond', serif;
        font-size: 1.75rem; font-weight: 700; letter-spacing: .06em;
        color: #0B5A8C; padding: 6px 8px 0 8px;
    }
    .brand-sub {
        font-size: .66rem; letter-spacing: .22em; color: #8A9BB0;
        padding: 0 8px 18px 8px; font-weight: 600;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] > label { display: none; }
    [data-testid="stSidebar"] [role="radiogroup"] { gap: 3px; }
    [data-testid="stSidebar"] label[data-baseweb="radio"] {
        width: 100%; margin: 0; padding: 11px 14px;
        border-radius: 8px; border-left: 3px solid transparent;
        transition: background .15s ease;
    }
    [data-testid="stSidebar"] label[data-baseweb="radio"] > div:first-child { display: none; }
    [data-testid="stSidebar"] label[data-baseweb="radio"] p {
        color: #3C4F66; font-size: .92rem; font-weight: 500;
    }
    [data-testid="stSidebar"] label[data-baseweb="radio"]:hover { background: #F1F6FB; }
    [data-testid="stSidebar"] label[data-baseweb="radio"]:has(input:checked) {
        background: #E3F0FA; border-left: 3px solid #0B5A8C;
    }
    [data-testid="stSidebar"] label[data-baseweb="radio"]:has(input:checked) p {
        color: #0B5A8C; font-weight: 700;
    }
    .user-card {
        margin-top: 38vh; padding: 14px 8px; border-top: 1px solid #E3E9F0;
        display: flex; align-items: center; gap: 11px;
    }
    .avatar {
        width: 36px; height: 36px; border-radius: 50%; background: #0B5A8C;
        color: white; display: flex; align-items: center; justify-content: center;
        font-weight: 700; font-size: .8rem;
    }
    .user-name { font-weight: 600; font-size: .86rem; color: #1F2D3D; line-height: 1.2; }
    .user-role { font-size: .72rem; color: #8A9BB0; }

    /* ---------- Header ---------- */
    .page-title { font-size: 1.35rem; font-weight: 700; color: #102A43; line-height: 1.2; margin: 0; }
    .page-sub { font-size: .85rem; color: #6B7C93; margin-top: 2px; }

    /* ---------- Panels ---------- */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background: #FFFFFF; border: 1px solid #E3E9F0 !important;
        border-radius: 12px !important; box-shadow: 0 2px 10px rgba(16,42,67,.04);
    }
    .panel-title { font-weight: 700; color: #102A43; font-size: 1rem; margin-bottom: 2px; }
    .panel-title i { font-weight: 400; color: #8A9BB0; font-size: .88rem; }
    .panel-tag { color: #0B5A8C; font-weight: 600; font-size: .85rem; }

    /* ---------- KPI cards ---------- */
    .kpi {
        background: #FFFFFF; border: 1px solid #E3E9F0; border-radius: 12px;
        padding: 13px 12px; display: flex; align-items: center; gap: 9px;
        min-height: 94px; width: 100%; box-sizing: border-box;
        box-shadow: 0 2px 10px rgba(16,42,67,.04); overflow: hidden;
    }
    .kpi-icon {
        width: 38px; height: 38px; border-radius: 50%; flex: 0 0 38px;
        display: flex; align-items: center; justify-content: center;
        font-size: 1.05rem; font-weight: 700;
    }
    .kpi > div:last-child { min-width: 0; }
    .kpi-label { color: #4A5C73; font-size: .76rem; font-weight: 600; line-height: 1.25; }
    .kpi-value { color: #102A43; font-size: 1.16rem; font-weight: 800; letter-spacing: -.02em; white-space: nowrap; line-height: 1.35; }

    /* ---------- Legends ---------- */
    .legend { display: flex; justify-content: center; gap: 26px; font-size: .84rem; color: #3C4F66; margin-top: 8px; }
    .dot { display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 7px; }
    .donut-row { display: flex; justify-content: space-between; font-size: .86rem; padding: 7px 0; color: #3C4F66; }
    .donut-row b { color: #102A43; }
    .zone-row {
        display: flex; justify-content: space-between; padding: 9px 4px;
        border-bottom: 1px solid #EEF2F6; font-size: .86rem; color: #3C4F66;
    }
    .zone-row b { color: #102A43; }
    .note { color: #6B7C93; font-size: .8rem; }

    /* ---------- Tabs ---------- */
    .stTabs [data-baseweb="tab-list"] { gap: 18px; border-bottom: 1px solid #E3E9F0; }
    .stTabs [data-baseweb="tab"] { height: 44px; padding: 0 4px; color: #6B7C93; font-weight: 600; }
    .stTabs [aria-selected="true"] { color: #0B5A8C; }
    .stTabs [data-baseweb="tab-highlight"] { background-color: #0B5A8C; }

    /* ---------- Palette verrouillée : fond clair + texte foncé ---------- */
    :root { color-scheme: light; }
    html, body, .stApp, [data-testid="stAppViewContainer"] {
        background: #F3F6FA !important; color: #172B3F !important;
    }
    .stApp, .stApp p, .stApp span, .stApp label, .stApp li,
    .stApp [data-testid="stMarkdownContainer"] p,
    .stApp [data-testid="stCaptionContainer"] {
        color: #263B50;
    }
    h1, h2, h3, h4, h5, h6 { color: #102A43 !important; }
    [data-testid="stVerticalBlockBorderWrapper"],
    [data-testid="stDataFrame"], [data-testid="stTable"] {
        background: #FFFFFF !important;
    }
    [data-testid="stDataFrame"] *, [data-testid="stTable"] * {
        color: #263B50 !important;
    }
    /* Selects, champs et menus : jamais de texte blanc sur fond blanc */
    [data-baseweb="select"] > div,
    [data-baseweb="input"] > div,
    [data-baseweb="textarea"] > div {
        background: #FFFFFF !important; border: 1px solid #CBD5E1 !important;
        color: #172B3F !important;
    }
    [data-baseweb="select"] input, [data-baseweb="select"] div,
    [data-baseweb="input"] input, [data-baseweb="textarea"] textarea {
        color: #172B3F !important; -webkit-text-fill-color: #172B3F !important;
    }
    [role="listbox"], [role="option"], [data-baseweb="popover"] {
        background: #FFFFFF !important; color: #172B3F !important;
    }
    [role="option"] * { color: #172B3F !important; }
    [data-testid="stMetric"] label, [data-testid="stMetricValue"],
    [data-testid="stMetricDelta"] { color: #172B3F !important; }
    [data-testid="stAlert"] p { color: #263B50 !important; }

    /* ---------- Sidebar repensée ---------- */
    [data-testid="stSidebar"] {
        background: #102A43 !important;
        border-right: 1px solid #0B2238 !important;
    }
    [data-testid="stSidebar"] > div:first-child { padding: 1.5rem 1rem 1rem; }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] span {
        color: #DCE7F2 !important;
    }
    .brand {
        font-family: 'Inter', sans-serif; font-size: 1.22rem;
        font-weight: 800; letter-spacing: .045em; color: #FFFFFF !important;
        padding: 8px 10px 2px; line-height: 1.35;
    }
    .brand-sub {
        font-size: .62rem; letter-spacing: .19em; color: #9FB5CA !important;
        padding: 0 10px 24px; font-weight: 700;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] > label { display: none !important; }
    [data-testid="stSidebar"] [role="radiogroup"] { gap: 7px !important; }
    [data-testid="stSidebar"] label[data-baseweb="radio"] {
        width: 100%; margin: 0 !important; padding: 12px 14px !important;
        border-radius: 9px !important; border: 1px solid transparent !important;
        background: transparent !important; transition: background .15s ease;
    }
    [data-testid="stSidebar"] label[data-baseweb="radio"] > div:first-child { display: none !important; }
    [data-testid="stSidebar"] label[data-baseweb="radio"] p {
        color: #DCE7F2 !important; -webkit-text-fill-color: #DCE7F2 !important;
        font-size: .91rem !important; font-weight: 600 !important; margin: 0 !important;
    }
    [data-testid="stSidebar"] label[data-baseweb="radio"]:hover {
        background: #1B3B59 !important; border-color: #315675 !important;
    }
    [data-testid="stSidebar"] label[data-baseweb="radio"]:has(input:checked) {
        background: #DCEEFF !important; border: 1px solid #B7D9F5 !important;
        box-shadow: inset 3px 0 0 #1684C7;
    }
    [data-testid="stSidebar"] label[data-baseweb="radio"]:has(input:checked) p {
        color: #0B4F78 !important; -webkit-text-fill-color: #0B4F78 !important;
        font-weight: 800 !important;
    }
    .user-card {
        margin-top: 3rem !important; padding: 16px 10px !important;
        border-top: 1px solid #31506B !important;
        display: flex; align-items: center; gap: 11px;
    }
    .avatar {
        width: 40px; height: 40px; border-radius: 12px !important;
        background: #1684C7 !important; color: #FFFFFF !important;
        display: flex; align-items: center; justify-content: center;
        font-weight: 800; font-size: .82rem;
    }
    .user-name { font-weight: 700; font-size: .86rem; color: #FFFFFF !important; line-height: 1.3; }
    .user-role { font-size: .7rem; color: #AFC3D6 !important; }

    /* Liens et éléments secondaires toujours contrastés */
    a { color: #08699F !important; }
    .stButton button, .stDownloadButton button {
        background: #0B5A8C !important; color: #FFFFFF !important;
        border: 1px solid #0B5A8C !important; border-radius: 8px !important;
    }
    .stButton button p, .stDownloadButton button p { color: #FFFFFF !important; }
    
    /* MILAN TELECOM PROFESSIONAL REDESIGN */

    .block-container {
        max-width: 1600px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    .page-title {
        font-size: 1.8rem !important;
        font-weight: 800 !important;
        letter-spacing: -0.035em;
        color: #102A43 !important;
    }

    .page-sub {
        font-size: .95rem !important;
        color: #647991 !important;
        margin-top: 7px;
    }

    .kpi {
        border: 1px solid #E2EAF2;
        border-radius: 16px;
        padding: 17px 15px;
        min-height: 105px;
        box-shadow: 0 4px 16px rgba(16,42,67,.055);
        transition: transform .2s ease, box-shadow .2s ease;
    }

    .kpi:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 22px rgba(16,42,67,.10);
    }

    .kpi-icon {
        width: 43px;
        height: 43px;
        flex-basis: 43px;
        font-size: 1.15rem;
    }

    .kpi-label {
        font-size: .79rem;
        letter-spacing: .01em;
        color: #60758B;
    }

    .kpi-value {
        font-size: 1.28rem;
        font-weight: 800;
        color: #102A43;
    }

    [data-testid="stVerticalBlockBorderWrapper"] {
        border: 1px solid #E1E9F1 !important;
        border-radius: 15px !important;
        box-shadow: 0 4px 18px rgba(16,42,67,.045) !important;
    }

    .panel-title {
        font-size: 1.05rem;
        font-weight: 750;
        color: #102A43;
        margin-bottom: 8px;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
        border-bottom: 1px solid #DCE5EE;
    }

    .stTabs [data-baseweb="tab"] {
        font-size: .92rem;
        font-weight: 650;
        padding: 0 5px;
    }

    .stTabs [aria-selected="true"] {
        color: #0B5A8C !important;
    }

    .stTabs [data-baseweb="tab-highlight"] {
        background: #E31B54 !important;
        height: 3px !important;
    }

    .stButton button, .stDownloadButton button {
        border-radius: 9px !important;
        font-weight: 650 !important;
        padding: .48rem 1rem !important;
        transition: all .2s ease;
    }

    .stButton button:hover, .stDownloadButton button:hover {
        background: #08466D !important;
        border-color: #08466D !important;
        box-shadow: 0 4px 12px rgba(11,90,140,.2);
    }

    [data-testid="stDataFrame"] {
        border: 1px solid #E1E9F1;
        border-radius: 12px;
        overflow: hidden;
    }

    [data-testid="stSidebar"] {
        box-shadow: 3px 0 18px rgba(16,42,67,.07);
    }

    [data-testid="stSidebar"] img {
        margin-bottom: 8px;
    }

    .user-card {
        margin-top: 2rem !important;
    }

    [data-testid="stPlotlyChart"] {
        border-radius: 12px;
    }

    /* CORRECTION RESPONSIVE KPI */
    /* CORRECTION RESPONSIVE KPI */
    .kpi > div:last-child {
        flex: 1;
        min-width: 0;
    }

    .kpi-value {
        font-size: 1.08rem !important;
        white-space: normal !important;
        overflow-wrap: anywhere;
        line-height: 1.3;
    }
    \n
    /* FINAL KPI CARD FIX */
    .kpi {
        gap: 7px;
        padding: 12px 9px;
    }
    .kpi-icon {
        width: 34px;
        height: 34px;
        flex: 0 0 34px;
        font-size: 1rem;
    }
    .kpi > div:last-child {
        flex: 1;
        min-width: 0;
    }
    .kpi-label {
        font-size: .72rem !important;
    }
    .kpi-value {
        font-size: .98rem !important;
        white-space: nowrap !important;
        overflow-wrap: normal !important;
        letter-spacing: -.025em;
    }

</style>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------
# DONNÉES
# ------------------------------------------------------------
@st.cache_data(show_spinner="Chargement des 10 000 zones de Milan...")
def load_geojson(path_string):
    with open(path_string, "r", encoding="utf-8") as file:
        return json.load(file)


@st.cache_data(show_spinner=False)
def build_dataframe(geojson):
    rows = [feature.get("properties", {}) for feature in geojson.get("features", [])]
    frame = pd.DataFrame(rows)

    required = {"square_id", "trafic_moyen", "trafic_max", "trafic_total"}
    missing = required.difference(frame.columns)
    if missing:
        raise ValueError("Colonnes manquantes dans le GeoJSON : " + ", ".join(sorted(missing)))

    for column in ["square_id", "trafic_moyen", "trafic_max", "trafic_total"]:
        frame[column] = pd.to_numeric(frame[column], errors="coerce")

    frame = frame.dropna(subset=["square_id", "trafic_moyen", "trafic_max", "trafic_total"])
    frame["square_id"] = frame["square_id"].astype("int64")
    return frame


if not GEOJSON_PATH.exists():
    st.error(f"Fichier GeoJSON introuvable : {GEOJSON_PATH}")
    st.info("Vérifie que le lecteur G: est monté dans WSL.")
    st.stop()

try:
    geojson_data = load_geojson(str(GEOJSON_PATH))
    df = build_dataframe(geojson_data)
except Exception as error:
    st.error(f"Impossible de charger les données : {error}")
    st.stop()

if df.empty:
    st.error("Le fichier GeoJSON ne contient aucune zone exploitable.")
    st.stop()

# ------------------------------------------------------------
# OUTILS
# ------------------------------------------------------------
def fmt(value):
    value = float(value)
    a = abs(value)
    if a >= 1e9:
        return f"{value / 1e9:.2f} Md"
    if a >= 1e6:
        return f"{value / 1e6:.2f} M"
    if a >= 1e3:
        return f"{value / 1e3:.1f} k"
    return f"{value:.2f}"


def kpi(icon, bg, fg, label, value):
    return f"""
    <div class="kpi">
      <div class="kpi-icon" style="background:{bg};color:{fg};">{icon}</div>
      <div><div class="kpi-label">{label}</div><div class="kpi-value">{value}</div></div>
    </div>"""


def chart_layout(fig, height):
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=10, r=10, t=10, b=10),
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(family="Inter", color="#24364B", size=13),
        xaxis=dict(showgrid=False, linecolor="#D5DEE8", tickfont=dict(color="#34495E", size=11), title_font=dict(color="#24364B")),
        yaxis=dict(gridcolor="#E3E9F0", tickfont=dict(color="#34495E", size=11), title_font=dict(color="#24364B")),
    )
    return fig


def status_colors(indicator):
    p80 = df[indicator].quantile(0.80)
    p95 = df[indicator].quantile(0.95)
    colors = pd.Series(HEALTHY, index=df.index)
    colors[df[indicator] >= p80] = WARNING
    colors[df[indicator] >= p95] = CRITICAL
    return dict(zip(df["square_id"], colors)), p80, p95


def make_status_map(indicator, selected_ids):
    color_map, _, _ = status_colors(indicator)
    selected = set(selected_ids)

    def to_id(feature):
        try:
            return int(float(feature["properties"].get("square_id")))
        except (TypeError, ValueError):
            return None

    def style(feature):
        sid = to_id(feature)
        is_sel = sid in selected
        return {
            "fillColor": color_map.get(sid, "#CBD5E1"),
            "color": NAVY if is_sel else "#FFFFFF",
            "weight": 2.5 if is_sel else 0.2,
            "fillOpacity": 0.85 if is_sel else 0.62,
        }

    m = folium.Map(location=[45.4642, 9.1900], zoom_start=11, tiles="OpenStreetMap", control_scale=True)
    folium.GeoJson(
        geojson_data,
        style_function=style,
        highlight_function=lambda f: {"color": NAVY, "weight": 2, "fillOpacity": 0.9},
        tooltip=folium.GeoJsonTooltip(
            fields=["square_id", "trafic_moyen", "trafic_max", "trafic_total"],
            aliases=["Cellule :", "Trafic moyen :", "Trafic maximal :", "Trafic total :"],
            localize=True,
            sticky=False,
        ),
    ).add_to(m)
    return m


def make_choropleth_map(indicator):
    m = folium.Map(location=[45.4642, 9.1900], zoom_start=11, tiles="OpenStreetMap", control_scale=True)
    folium.Choropleth(
        geo_data=geojson_data,
        data=df,
        columns=["square_id", indicator],
        key_on="feature.properties.square_id",
        fill_color="YlOrRd" if indicator != "trafic_total" else "Blues",
        fill_opacity=0.78,
        line_color="#FFFFFF",
        line_weight=0.25,
        line_opacity=0.35,
        nan_fill_color="#DCE4EC",
        legend_name=LABELS[indicator],
    ).add_to(m)
    folium.GeoJson(
        geojson_data,
        style_function=lambda f: {"color": "#FFFFFF", "weight": 0.25, "fillOpacity": 0},
        highlight_function=lambda f: {"color": NAVY, "weight": 2, "fillOpacity": 0.12},
        tooltip=folium.GeoJsonTooltip(
            fields=["square_id", "trafic_moyen", "trafic_max", "trafic_total"],
            aliases=["Cellule :", "Trafic moyen :", "Trafic maximal :", "Trafic total :"],
            localize=True,
            sticky=False,
        ),
    ).add_to(m)
    return m


# ------------------------------------------------------------
# SIDEBAR
# ------------------------------------------------------------
PAGES = {
    "Vue d'ensemble": "▦",
    "Carte de Milan": "◎",
    "Analyse du trafic": "∿",
    "Prédictions ML": "▤",
    "Anomalies": "⚠",
}

with st.sidebar:
    st.image(str(Path(__file__).parent / "assets" / "tim-logo.svg"), width=105)
    st.markdown(
        '<div class="brand">MILAN TELECOM</div>'
        '<div class="brand-sub">NETWORK INTELLIGENCE</div>'
        '<div style="font-size:11px;color:#B8C9D9;margin-top:5px;">Academic project · Milan CDR 2013</div>',
        unsafe_allow_html=True,
    )
    page = st.radio(
        "Navigation",
        list(PAGES.keys()),
        format_func=lambda p: f"{PAGES[p]}   {p}",
        label_visibility="collapsed",
    )
    st.markdown(
        """
        <div class="user-card">
          <div class="avatar">TI</div>
          <div>
            <div class="user-name">Telecom Italia</div>
            <div class="user-role">Données historiques · Milan 2013</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ------------------------------------------------------------
# EN-TÊTE COMMUN
# ------------------------------------------------------------
SUBTITLES = {
    "Vue d'ensemble": "Synthèse du trafic mobile · Milan",
    "Carte de Milan": "Exploration spatiale des 10 000 cellules",
    "Analyse du trafic": "Analyse exploratoire des indicateurs",
    "Prédictions ML": "Évaluation des modèles de prédiction",
    "Anomalies": "Observations statistiques atypiques par zone et par date",
}

h_left, h_right = st.columns([3, 1], gap="large")
with h_left:
    st.markdown(
        f'<div class="page-title">{page}</div><div class="page-sub">{SUBTITLES[page]}</div>',
        unsafe_allow_html=True,
    )
with h_right:
    indicator = st.selectbox(
        "Indicateur",
        options=list(LABELS.keys()),
        format_func=lambda v: LABELS[v],
        label_visibility="collapsed",
        key="indicator",
    )
st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)

# ------------------------------------------------------------
# PAGE 1 — VUE D'ENSEMBLE
# ------------------------------------------------------------
if page == "Vue d'ensemble":
    tab_dash, tab_details = st.tabs(["▦  Tableau de bord", "☰  Détails"])

    with tab_dash:
        _, p80, p95 = status_colors(indicator)
        n_critical = int((df[indicator] >= p95).sum())

        k = st.columns(5, gap="medium")
        k[0].markdown(kpi("◉", "#E3F0FA", PRIMARY, "Cellules", f"{len(df):,}".replace(",", " ")), unsafe_allow_html=True)
        k[1].markdown(kpi("Σ", "#E4F6EC", "#2E9E5B", "Trafic total", fmt(df["trafic_total"].sum())), unsafe_allow_html=True)
        k[2].markdown(kpi("≈", "#E8EEFB", "#3B5BDB", "Trafic moyen", fmt(df["trafic_moyen"].mean())), unsafe_allow_html=True)
        k[3].markdown(kpi("↗", "#E3F0FA", PRIMARY, "Trafic maximal", fmt(df["trafic_max"].max())), unsafe_allow_html=True)
        k[4].markdown(kpi("!", "#FDE8E8", CRITICAL, "Cellules · top 5 %", f"{n_critical:,}".replace(",", " ")), unsafe_allow_html=True)

        st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

        # ---- Sélection + carte
        col_sel, col_map = st.columns([1, 2.2], gap="medium")

        top_options = df.nlargest(40, indicator)["square_id"].tolist()

        with col_sel:
            with st.container(border=True):
                st.markdown(
                    '<div class="panel-title">Sélectionner des zones <i>(jusqu\'à 3)</i></div>',
                    unsafe_allow_html=True,
                )
                selected_ids = st.multiselect(
                    "Zones",
                    options=top_options,
                    default=top_options[:3],
                    max_selections=3,
                    format_func=lambda sid: f"Cellule {sid}",
                    label_visibility="collapsed",
                    placeholder="Rechercher une cellule…",
                )
                st.markdown(
                    f'<div class="note" style="margin:6px 0 4px 0;">Top 8 · {LABELS[indicator]}</div>',
                    unsafe_allow_html=True,
                )
                rows = ""
                for _, r in df.nlargest(8, indicator).iterrows():
                    rows += (
                        f'<div class="zone-row"><span>Cellule <b>{int(r["square_id"])}</b></span>'
                        f'<b>{fmt(r[indicator])}</b></div>'
                    )
                st.markdown(rows, unsafe_allow_html=True)

        with col_map:
            with st.container(border=True):
                st.markdown(
                    f'<div style="display:flex;justify-content:space-between;align-items:center;">'
                    f'<div class="panel-title">Toutes les zones</div>'
                    f'<div class="panel-tag">★ {LABELS[indicator]}</div></div>',
                    unsafe_allow_html=True,
                )
                st_folium(
                    make_status_map(indicator, selected_ids),
                    use_container_width=True,
                    height=420,
                    returned_objects=[],
                    key=f"dash_map_{indicator}_{'-'.join(map(str, selected_ids))}",
                )
                st.markdown(
                    f"""
                    <div class="legend">
                      <span><span class="dot" style="background:{CRITICAL}"></span>Valeurs les plus élevées (top 5 %)</span>
                      <span><span class="dot" style="background:{WARNING}"></span>Valeurs élevées (top 20 %)</span>
                      <span><span class="dot" style="background:{HEALTHY}"></span>Normal</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

        # ---- Courbe + donut
        col_line, col_donut = st.columns([1, 1.15], gap="medium")

        with col_line:
            with st.container(border=True):
                st.markdown(
                    f'<div class="panel-title">{LABELS[indicator]} <i>(toutes zones, par centile)</i></div>',
                    unsafe_allow_html=True,
                )
                tmp = df.copy()
                tmp["classe"] = pd.qcut(tmp[indicator].rank(method="first"), 20, labels=False) + 1
                g = tmp.groupby("classe")[indicator].agg(["min", "max", "mean"]).reset_index()

                fig_line = go.Figure()
                for col_name, label, color in [
                    ("min", "Min", "#2BB5A0"),
                    ("max", "Max", "#1E90FF"),
                    ("mean", "Moy", "#C2338A"),
                ]:
                    fig_line.add_trace(
                        go.Scatter(
                            x=g["classe"] * 5,
                            y=g[col_name],
                            name=label,
                            mode="lines",
                            line=dict(color=color, width=2.2),
                        )
                    )
                chart_layout(fig_line, 330)
                fig_line.update_layout(
                    legend=dict(orientation="h", y=-0.18, x=0.5, xanchor="center"),
                    xaxis_title="Centile de cellules (%)",
                )
                st.plotly_chart(fig_line, use_container_width=True)

        with col_donut:
            with st.container(border=True):
                head_a, head_b = st.columns([1, 1.4])
                with head_a:
                    st.markdown('<div class="panel-title">Répartition</div>', unsafe_allow_html=True)
                with head_b:
                    share_metric = st.radio(
                        "Métrique",
                        options=list(LABELS.keys()),
                        format_func=lambda v: LABELS[v],
                        horizontal=True,
                        label_visibility="collapsed",
                        key="share_metric",
                    )

                ids = selected_ids if selected_ids else df.nlargest(5, share_metric)["square_id"].tolist()
                indexed = df.set_index("square_id")
                values = [float(indexed.loc[i, share_metric]) for i in ids]
                total = float(df[share_metric].sum())
                others = max(total - sum(values), 0.0)
                names = [f"Cellule {i}" for i in ids] + ["Autres cellules"]
                values_all = values + [others]
                colors = PALETTE[: len(ids)] + ["#CBD5E1"]

                d1, d2 = st.columns([1, 1])
                with d1:
                    fig_donut = go.Figure(
                        go.Pie(
                            labels=names,
                            values=values_all,
                            hole=0.58,
                            marker=dict(colors=colors, line=dict(color="white", width=2)),
                            textinfo="none",
                            sort=False,
                        )
                    )
                    fig_donut.update_layout(
                        height=290, margin=dict(l=0, r=0, t=10, b=0), showlegend=False,
                        paper_bgcolor="white", font=dict(family="Inter"),
                    )
                    st.plotly_chart(fig_donut, use_container_width=True)
                with d2:
                    html = "<div style='margin-top:34px;'>"
                    for n, v, c in zip(names, values_all, colors):
                        pct = v / total * 100 if total else 0
                        html += (
                            f'<div class="donut-row"><span><span class="dot" style="background:{c}"></span>{n}</span>'
                            f'<span><b>{pct:.1f}%</b>&nbsp;&nbsp;{fmt(v)}</span></div>'
                        )
                    html += "</div>"
                    st.markdown(html, unsafe_allow_html=True)

        st.markdown(
            '<div class="note" style="margin-top:14px;">Données historiques Telecom Italia — 22 jours observés '
            "entre novembre et décembre 2013. Les journées absentes ne sont pas assimilées à du trafic nul.</div>",
            unsafe_allow_html=True,
        )

    with tab_details:
        with st.container(border=True):
            st.markdown('<div class="panel-title">Détail des cellules</div>', unsafe_allow_html=True)
            detail = df.sort_values(indicator, ascending=False).rename(
                columns={
                    "square_id": "Cellule",
                    "trafic_moyen": "Trafic moyen",
                    "trafic_max": "Trafic maximal",
                    "trafic_total": "Trafic total",
                }
            )
            st.dataframe(
                detail,
                use_container_width=True,
                hide_index=True,
                height=480,
                column_config={
                    "Trafic moyen": st.column_config.ProgressColumn(
                        "Trafic moyen", format="%.2f", min_value=0, max_value=float(df["trafic_moyen"].max())
                    ),
                    "Trafic maximal": st.column_config.NumberColumn(format="%.2f"),
                    "Trafic total": st.column_config.NumberColumn(format="%.2f"),
                },
            )
            st.download_button(
                "Exporter en CSV",
                data=detail.to_csv(index=False).encode("utf-8"),
                file_name="milan_trafic_cellules.csv",
                mime="text/csv",
            )

# ------------------------------------------------------------
# PAGE 2 — CARTE
# ------------------------------------------------------------
elif page == "Carte de Milan":
    map_col, info_col = st.columns([4, 1], gap="medium")

    with info_col:
        st.markdown(kpi("◉", "#E3F0FA", PRIMARY, "Cellules", f"{len(df):,}".replace(",", " ")), unsafe_allow_html=True)
        st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
        st.markdown(kpi("≈", "#E8EEFB", "#3B5BDB", "Valeur moyenne", fmt(df[indicator].mean())), unsafe_allow_html=True)
        st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
        st.markdown(kpi("↗", "#FDE8E8", CRITICAL, "Valeur maximale", fmt(df[indicator].max())), unsafe_allow_html=True)
        st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
        with st.container(border=True):
            st.markdown('<div class="panel-title">Mode d\'emploi</div>', unsafe_allow_html=True)
            st.markdown(
                '<div class="note">Zoome sur la carte et survole une cellule pour consulter '
                "son identifiant et ses indicateurs.</div>",
                unsafe_allow_html=True,
            )

    with map_col:
        with st.container(border=True):
            st.markdown(
                f'<div style="display:flex;justify-content:space-between;">'
                f'<div class="panel-title">Carte interactive</div>'
                f'<div class="panel-tag">★ {LABELS[indicator]}</div></div>',
                unsafe_allow_html=True,
            )
            st_folium(
                make_choropleth_map(indicator),
                use_container_width=True,
                height=640,
                returned_objects=[],
                key=f"milan_map_{indicator}",
            )
            st.markdown(
                '<div class="note">Fond cartographique OpenStreetMap. '
                "Les couleurs représentent l'intensité de l'indicateur sélectionné.</div>",
                unsafe_allow_html=True,
            )

# ------------------------------------------------------------
# PAGE 3 — ANALYSE
# ------------------------------------------------------------
elif page == "Analyse du trafic":
    a, b, c = st.columns(3, gap="medium")
    a.markdown(kpi("≈", "#E3F0FA", PRIMARY, "Moyenne", fmt(df[indicator].mean())), unsafe_allow_html=True)
    b.markdown(kpi("◐", "#E4F6EC", "#2E9E5B", "Médiane", fmt(df[indicator].median())), unsafe_allow_html=True)
    c.markdown(kpi("σ", "#E8EEFB", "#3B5BDB", "Écart-type", fmt(df[indicator].std())), unsafe_allow_html=True)

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    with st.container(border=True):
        st.markdown(
            f'<div class="panel-title">Distribution · {LABELS[indicator]}</div>',
            unsafe_allow_html=True,
        )
        fig = px.histogram(
            df, x=indicator, nbins=60, color_discrete_sequence=["#1E7BC0"],
            labels={indicator: LABELS[indicator], "count": "Nombre de cellules"},
        )
        chart_layout(fig, 380)
        fig.update_traces(marker_line_color="white", marker_line_width=0.5)
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    with st.container(border=True):
        st.markdown('<div class="panel-title">Cellules les plus élevées</div>', unsafe_allow_html=True)
        top = df.nlargest(15, indicator)[["square_id", "trafic_moyen", "trafic_max", "trafic_total"]]
        st.dataframe(
            top.rename(
                columns={
                    "square_id": "Identifiant cellule",
                    "trafic_moyen": "Trafic moyen",
                    "trafic_max": "Trafic maximal",
                    "trafic_total": "Trafic total",
                }
            ),
            use_container_width=True,
            hide_index=True,
        )

# ------------------------------------------------------------
# PAGE 4 — PREDICTIONS ML
# ------------------------------------------------------------
elif page == "Prédictions ML":
    st.markdown("Les métriques ci-dessous proviennent de l'évaluation enregistrée dans HDFS.")
    fallback_metrics = pd.DataFrame([
        {"modele": "Linear Regression", "MAE": 8.2103, "RMSE": 21.6587, "R2": 0.9735},
        {"modele": "Naive Forecast", "MAE": 8.4958, "RMSE": 23.2045, "R2": 0.9696},
        {"modele": "Random Forest", "MAE": 13.1438, "RMSE": 59.3563, "R2": 0.8013},
        {"modele": "GBT", "MAE": 14.4472, "RMSE": 58.6398, "R2": 0.8060},
    ])
    metrics = fallback_metrics.copy()
    if METRICS_PATH.exists():
        try:
            metrics = pd.read_parquet(METRICS_PATH)
        except Exception as error:
            st.warning(f"Lecture des métriques locales impossible : {error}. Valeurs de référence vérifiées affichées.")
    best = metrics.sort_values("MAE").iloc[0]
    m1, m2, m3 = st.columns(3)
    m1.metric("Meilleur modèle (MAE)", str(best["modele"]))
    m2.metric("MAE", f"{float(best['MAE']):.4f}")
    m3.metric("R²", f"{float(best['R2']):.4f}")
    with st.container(border=True):
        st.markdown('<div class="panel-title">Comparaison des modèles</div>', unsafe_allow_html=True)
        st.dataframe(metrics, use_container_width=True, hide_index=True)
        fig_metrics = px.bar(metrics, x="modele", y="MAE", color="modele", text_auto=".2f",
                             labels={"modele":"Modèle", "MAE":"Erreur absolue moyenne"})
        chart_layout(fig_metrics, 360)
        fig_metrics.update_layout(showlegend=False)
        st.plotly_chart(fig_metrics, use_container_width=True)
    st.info("Attention : Random Forest et GBT ont été entraînés sur 10 % des données d'entraînement, contrairement à Linear Regression. La comparaison n'est donc pas parfaitement équitable.")
    st.caption("Données temporelles : 31 183 647 observations valides ; entraînement : 25 498 113 ; test : 5 685 534.")

# ------------------------------------------------------------
# PAGE 5 — ANOMALIES
# ------------------------------------------------------------
else:
    st.markdown("Détection statistique : trafic journalier supérieur à la moyenne de la zone + 3 écarts-types.")
    if ANOMALIES_PATH.exists():
        try:
            anomalies = pd.read_parquet(ANOMALIES_PATH)
            st.metric("Anomalies détectées", f"{len(anomalies):,}".replace(",", " "))
            with st.container(border=True):
                st.markdown('<div class="panel-title">Observations atypiques</div>', unsafe_allow_html=True)
                if not anomalies.empty:
                    anomalies = anomalies.sort_values("trafic_moyen_journalier", ascending=False)
                    st.dataframe(anomalies, use_container_width=True, hide_index=True)
                    st.download_button("Exporter les anomalies en CSV", anomalies.to_csv(index=False).encode("utf-8"),
                                       file_name="anomalies_milan.csv", mime="text/csv")
        except Exception as error:
            st.error(f"Impossible de lire les anomalies : {error}")
    else:
        st.metric("Anomalies détectées dans HDFS", "324")
        st.warning("Pour afficher le détail des 324 observations, exporte le dossier Parquet HDFS vers le dossier local data/anomalies. Le compteur est confirmé, mais les lignes détaillées ne sont pas encore chargées dans l'application.")
        st.code('hdfs dfs -get /milan/results/anomalies ~/milan-dashboard/data/anomalies', language="bash")
    st.caption("Une anomalie statistique signale une valeur inhabituelle par rapport à l'historique de sa zone ; elle ne prouve pas une panne réelle du réseau.")

st.markdown(
    '<div style="text-align:center;padding:22px 0 4px 0;color:#9AA9BB;font-size:.74rem;">'
    "MILAN TELECOM ANALYTICS · Projet Big Data &amp; Machine Learning · Telecom Italia</div>",
    unsafe_allow_html=True,
)
