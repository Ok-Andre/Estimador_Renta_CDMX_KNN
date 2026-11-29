"""Interfaz Streamlit (RF04, RF05, RF06, RF07).  Ejecutar:  streamlit run app.py"""
import base64
import html
import json
import math
from pathlib import Path

import joblib
import folium
import numpy as np
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

from branca.element import Element, MacroElement
from jinja2 import Template
from common import CLASES, SERVICIOS

st.set_page_config(
    page_title="Rango de precio de renta en CDMX",
    page_icon="⌂",
    layout="wide",
    initial_sidebar_state="collapsed",
)
BASE = Path(__file__).parent
ESTIMATE_ART = base64.b64encode(
    (BASE / "estimate-illustration.svg").read_bytes()
).decode("ascii")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Archivo+Black&family=Inter:wght@400;500;600;700;800&display=swap');
    :root {
        --ink: #101c26;
        --petrol: #1d3040;
        --brand: #3d6678;
        --brand-dark: #2c4e5e;
        --brand-rgb: 61, 102, 120;
        --crema: #f5ecd9;
        --paper: #fbf5e6;
        --amber: #e8b875;
        --sky: #a9cbd3;
        --salmon: #e8a58d;
        --muted: #55646d;
        --line: #101c26;
        --surface: #fbf5e6;
        --display: 'Archivo Black', 'Arial Black', Impact, sans-serif;
        --hard: 4px 4px 0 var(--ink);
        --motion-smooth: cubic-bezier(.16,1,.3,1);
    }
    html, body, [data-testid="stAppViewContainer"] { font-family: Inter, ui-sans-serif, system-ui, sans-serif; }
    [data-testid="stAppViewContainer"] { background: var(--crema); color: var(--ink); }
    [data-testid="stHeader"] { background: transparent; }
    .block-container { max-width: 1440px; padding-top: 1.5rem; padding-bottom: 4rem; }
    [data-testid="stSidebar"] { background: var(--surface); border-right: 2px solid var(--ink); }
    h1, h2, h3, h4 { color: var(--ink); font-family: var(--display); font-weight: 400; letter-spacing: -.01em; }
    [data-testid="stCaptionContainer"] p,
    [data-testid="stMarkdownContainer"] p { color: var(--muted); }
    [data-testid="stWidgetLabel"] p { color: var(--ink); font-weight: 700; }

    /* ---------- Marca y hero ---------- */
    .brand-bar {
        display: flex; align-items: center; justify-content: space-between;
        margin: .2rem .2rem 1.1rem; color: var(--ink);
    }
    .brand-name { font-family: var(--display); font-size: 1.35rem; letter-spacing: -.01em; }
    .brand-tag {
        padding: .4rem .8rem; border: 2px solid var(--ink); border-radius: 999px;
        color: var(--ink); background: var(--amber);
        font-size: .76rem; font-weight: 800; letter-spacing: .04em; text-transform: uppercase;
    }
    .hero {
        position: relative; overflow: hidden;
        padding: clamp(2rem, 5vw, 4rem); margin: 0 0 1.6rem;
        border: 2px solid var(--ink); border-radius: 18px; color: var(--crema);
        background: var(--petrol); box-shadow: 7px 7px 0 var(--ink);
    }
    .hero > * { position: relative; z-index: 1; }
    .hero::after {
        content: "CDMX"; position: absolute; right: -.03em; bottom: -.2em; z-index: 0;
        font-family: var(--display); font-size: clamp(7rem, 21vw, 17rem); line-height: 1;
        color: transparent; -webkit-text-stroke: 2px rgba(245,236,217,.2); pointer-events: none;
    }
    .hero-kicker {
        display: inline-flex; align-items: center; margin-bottom: .9rem;
        padding: .38rem .8rem; border: 2px solid var(--ink); border-radius: 999px;
        color: var(--ink); background: var(--amber);
        font-size: .72rem; font-weight: 800; letter-spacing: .08em; text-transform: uppercase;
    }
    .hero h1 {
        max-width: 860px; margin: .3rem 0 .9rem; color: var(--crema);
        font-family: var(--display); font-weight: 400; text-transform: uppercase;
        font-size: clamp(2.3rem, 5.4vw, 4.6rem) !important; line-height: .98; letter-spacing: -.01em;
    }
    .hero h1 .hl { color: var(--amber); }
    .hero p { max-width: 560px; margin: 0; color: rgba(245,236,217,.82); font-size: 1.05rem; line-height: 1.65; }
    .hero-proof { display: flex; flex-wrap: wrap; gap: .6rem; margin-top: 1.6rem; }
    .hero-proof span {
        padding: .45rem .8rem; border: 2px solid var(--ink); border-radius: 999px;
        color: var(--ink); background: var(--amber); font-size: .78rem; font-weight: 800;
    }
    .hero-proof span:nth-child(2) { background: var(--sky); }
    .hero-proof span:nth-child(3) { background: var(--salmon); }
    .hero-proof strong { color: var(--ink); font-family: var(--display); font-weight: 400; }

    /* ---------- Títulos de sección ---------- */
    .section-heading {
        display: inline-block; margin: 1.3rem 0 .8rem; padding-bottom: .12rem;
        border-bottom: 5px solid var(--amber); color: var(--ink);
        font-family: var(--display); font-size: 1.3rem; font-weight: 400;
        letter-spacing: .005em; text-transform: uppercase;
    }
    .map-hint { margin: -.3rem 0 .9rem; color: var(--muted); font-size: .9rem; }
    .selected-zone {
        display: inline-flex; align-items: center; margin: 0 .12rem; padding: .2rem .62rem;
        border: 2px solid var(--ink); border-radius: 999px; color: var(--ink); background: var(--amber);
        font-size: .83rem; font-weight: 800; vertical-align: middle;
        animation: zone-selection-confirm .52s var(--motion-smooth) .05s both;
    }

    /* ---------- Formulario ---------- */
    .form-intro {
        position: relative; overflow: hidden; padding: 1.2rem 1.4rem; margin: .2rem 0 1.4rem;
        border: 2px solid var(--ink); border-radius: 14px; color: var(--crema);
        background: var(--petrol); box-shadow: var(--hard);
    }
    .form-intro-meta { display: flex; align-items: center; justify-content: space-between; gap: .75rem; margin-bottom: .65rem; }
    .form-intro-kicker { color: var(--amber); font-size: .68rem; font-weight: 800; letter-spacing: .12em; }
    .form-intro-step {
        padding: .25rem .6rem; border: 2px solid var(--crema); border-radius: 999px;
        color: var(--crema); font-size: .68rem; font-weight: 800;
    }
    .form-intro-title {
        margin-bottom: .3rem; color: var(--crema); font-family: var(--display);
        font-size: clamp(1.4rem, 2.4vw, 1.9rem); font-weight: 400; line-height: 1.1; text-transform: uppercase;
    }
    .form-intro-copy { color: rgba(245,236,217,.82); font-size: .88rem; line-height: 1.5; }
    .form-intro-zone { display: inline-flex; align-items: center; gap: .35rem; margin-right: .3rem; color: var(--amber); font-weight: 800; }
    .form-intro-zone::before { width: 8px; height: 8px; border-radius: 2px; background: var(--amber); content: ""; }
    .form-progress { display: flex; gap: .35rem; margin-top: 1rem; }
    .form-progress span { width: 2.2rem; height: 5px; border-radius: 99px; background: rgba(245,236,217,.3); }
    .form-progress span:first-child { background: var(--amber); }
    .form-section-heading {
        display: flex; align-items: center; gap: .65rem; margin: .3rem 0 .8rem; color: var(--ink);
        font-family: var(--display); font-size: .98rem; font-weight: 400; text-transform: uppercase;
    }
    .form-section-index {
        display: inline-flex; align-items: center; justify-content: center;
        width: 1.8rem; height: 1.8rem; flex: 0 0 1.8rem; border: 2px solid var(--ink); border-radius: 8px;
        color: var(--ink); background: var(--amber); font-family: var(--display); font-size: .75rem; font-weight: 400;
    }
    .form-summary {
        display: flex; align-items: center; justify-content: space-between; gap: .8rem;
        padding: .85rem 1rem; margin: .9rem 0 1rem; border: 2px solid var(--ink); border-radius: 12px;
        background: var(--sky);
    }
    .form-summary-label { display: block; margin-bottom: .18rem; color: var(--ink); font-size: .64rem; font-weight: 800; letter-spacing: .1em; text-transform: uppercase; }
    .form-summary-details { color: var(--ink); font-size: .9rem; font-weight: 800; }
    .form-summary-extras {
        flex: 0 0 auto; padding: .35rem .65rem; border: 2px solid var(--ink); border-radius: 999px;
        color: var(--ink); background: var(--amber); font-size: .72rem; font-weight: 800;
    }

    /* ---------- Resultado ---------- */
    .estimate-panel {
        position: relative; overflow: hidden; padding: 1.7rem 1.9rem; margin: .75rem 0 1.4rem;
        border: 2px solid var(--ink); border-radius: 16px; background: var(--amber);
        box-shadow: 6px 6px 0 var(--ink);
    }
    .estimate-copy { position: relative; z-index: 1; max-width: 68%; }
    .estimate-art {
        position: absolute; right: .6rem; bottom: -.15rem; width: 34%; max-height: 100%;
        object-fit: contain; object-position: right bottom; pointer-events: none;
    }
    .estimate-kicker { margin-bottom: .45rem; color: var(--ink); font-size: .76rem; font-weight: 800; letter-spacing: .1em; text-transform: uppercase; }
    .estimate-category {
        display: inline-block; margin: 0 0 .4rem; padding: .15rem .7rem; border: 2px solid var(--ink); border-radius: 8px;
        color: var(--crema); background: var(--petrol);
        font-family: var(--display); font-size: 1.35rem; font-weight: 400; text-transform: uppercase;
    }
    .estimate-price {
        margin: .25rem 0; color: var(--ink); font-family: var(--display); font-weight: 400;
        font-size: clamp(2.5rem, 4.4vw, 3.6rem); letter-spacing: -.02em;
    }
    .estimate-range { color: var(--ink); font-size: .94rem; }
    .probability-list { display: grid; gap: 1rem; margin-top: .7rem; }
    .probability-head { display: flex; justify-content: space-between; margin-bottom: .35rem; color: var(--ink); font-size: .86rem; font-weight: 800; }
    .probability-track { height: 16px; overflow: hidden; border: 2px solid var(--ink); border-radius: 99px; background: var(--paper); }
    .probability-fill { height: 100%; border-right: 2px solid var(--ink); }
    .result-label { margin-bottom: .4rem; color: var(--muted); font-size: .8rem; font-weight: 800; letter-spacing: .07em; text-transform: uppercase; }
    .result-value { margin: 0 0 .35rem; color: var(--ink); font-family: var(--display); font-size: 2rem; font-weight: 400; }
    .result-range { color: var(--ink); font-size: 1rem; font-weight: 700; }
    .result-note { margin-top: .65rem; color: var(--muted); font-size: .85rem; }

    /* ---------- Tarjetas de anuncios ---------- */
    [data-testid="stVerticalBlockBorderWrapper"] {
        border: 2px solid var(--ink) !important; border-radius: 14px;
        background: var(--paper); box-shadow: var(--hard);
    }
    .listing-location {
        display: inline-flex; padding: .3rem .65rem; border: 2px solid var(--ink); border-radius: 999px;
        color: var(--ink); background: var(--sky); font-size: .7rem; font-weight: 800;
    }
    .listing-price { margin: .3rem 0; color: var(--ink); font-family: var(--display); font-size: 1.6rem; font-weight: 400; letter-spacing: -.01em; }
    .listing-price span { color: var(--muted); font-family: Inter, sans-serif; font-size: .78rem; font-weight: 600; }
    .listing-meta { color: var(--muted); font-size: .85rem; line-height: 1.6; }
    .listing-art {
        display: flex; align-items: center; justify-content: space-between; min-height: 88px;
        margin: -.4rem -.35rem .8rem; padding: .8rem 1rem; overflow: hidden;
        border: 2px solid var(--ink); border-radius: 10px; background: var(--amber);
    }
    .listing-art.private { background: var(--sky); }
    .listing-art.shared { background: var(--salmon); }
    .listing-art.hotel { background: var(--crema); }
    .listing-art-icon { color: var(--ink); font-size: 2.35rem; }
    .listing-art-label { color: var(--ink); font-family: var(--display); font-size: .78rem; letter-spacing: .04em; text-transform: uppercase; }
    .listing-title { min-height: 3.3rem; margin: .7rem 0 .2rem; color: var(--ink); font-size: 1rem; font-weight: 700; line-height: 1.4; }

    /* ---------- Botones ---------- */
    div.stButton > button[kind="primary"] {
        min-height: 2.9rem; border: 2px solid var(--ink); border-radius: 10px; color: var(--ink);
        background: var(--amber); font-weight: 800; letter-spacing: .02em; text-transform: uppercase;
        box-shadow: 3px 3px 0 var(--ink);
        transition: transform .18s var(--motion-smooth), box-shadow .18s var(--motion-smooth), background-color .18s;
    }
    div.stButton > button[kind="primary"] p { color: var(--ink) !important; font-weight: 800; }
    div.stButton > button[kind="primary"]:hover {
        border: 2px solid var(--ink); color: var(--ink); background: #f0c88e;
        box-shadow: 5px 5px 0 var(--ink); transform: translate(-1px, -1px);
    }
    div.stButton > button[kind="primary"]:active { box-shadow: 1px 1px 0 var(--ink); transform: translate(2px, 2px); }
    .st-key-workflow-form div.stButton > button[kind="primary"] { min-height: 3.2rem; font-size: .98rem; }
    .st-key-workflow-results [data-testid="stButton"] button,
    .st-key-workflow-form-actions [data-testid="stButton"] button {
        min-height: 2.6rem; border: 2px solid var(--ink); border-radius: 10px;
        color: var(--ink) !important; background: var(--sky) !important; font-weight: 800;
        box-shadow: 2px 2px 0 var(--ink);
        transition: transform .18s var(--motion-smooth), box-shadow .18s var(--motion-smooth);
    }
    .st-key-workflow-results [data-testid="stButton"] button p,
    .st-key-workflow-form-actions [data-testid="stButton"] button p { color: var(--ink) !important; }
    .st-key-workflow-results [data-testid="stButton"] button:hover,
    .st-key-workflow-form-actions [data-testid="stButton"] button:hover {
        border-color: var(--ink); color: var(--ink) !important; background: var(--amber) !important;
        box-shadow: 4px 4px 0 var(--ink); transform: translate(-1px, -1px);
    }
    .st-key-workflow-results [data-testid="stHorizontalBlock"] { flex-direction: row !important; flex-wrap: nowrap !important; align-items: center; }
    .st-key-workflow-results [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] { flex: 0 0 auto !important; width: auto !important; min-width: max-content !important; }
    .st-key-workflow-results [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:last-child { flex: 1 1 0% !important; min-width: 0 !important; }
    [data-testid="stLinkButton"] a {
        border: 2px solid var(--ink); border-radius: 10px; color: var(--ink) !important;
        background: var(--paper); font-weight: 800; box-shadow: 2px 2px 0 var(--ink);
        transition: transform .18s var(--motion-smooth), box-shadow .18s var(--motion-smooth), background-color .18s;
    }
    [data-testid="stLinkButton"] a:hover { background: var(--amber); box-shadow: 4px 4px 0 var(--ink); transform: translate(-1px, -1px); }

    /* ---------- Controles ---------- */
    [data-testid="stTabs"] [role="tablist"] { gap: .5rem; border-bottom: 2px solid var(--ink); }
    [data-testid="stTabs"] button { font-family: var(--display); font-weight: 400; text-transform: uppercase; letter-spacing: .01em; color: var(--muted); }
    [data-testid="stTabs"] button[aria-selected="true"] { color: var(--ink); }
    [data-testid="stTabs"] [data-baseweb="tab-highlight"] { height: 5px; background: var(--amber); }
    [data-testid="stSlider"] [role="slider"] {
        z-index: 1; width: 30px; height: 30px; margin: 0 0 0 -8px; box-sizing: border-box;
        border: 2px solid var(--ink); background: var(--amber); box-shadow: 2px 2px 0 var(--ink);
        transition: box-shadow .2s var(--motion-smooth), transform .2s var(--motion-smooth);
    }
    [data-testid="stSlider"] [role="slider"]:focus-visible { box-shadow: 0 0 0 4px rgba(var(--brand-rgb),.35), 2px 2px 0 var(--ink); }
    [data-testid="stSlider"] [role="slider"]::after {
        display: block; width: 15px; height: 15px; background-position: center; background-repeat: no-repeat;
        background-size: contain; content: ""; pointer-events: none;
    }
    .st-key-_capacidad [role="slider"]::after {
        background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23101c26' stroke-width='2.4' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='12' cy='7' r='4'/%3E%3Cpath d='M5 21v-2a7 7 0 0 1 14 0v2'/%3E%3C/svg%3E");
    }
    .st-key-_habitaciones [role="slider"]::after {
        background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23101c26' stroke-width='2.4' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M3 19V5M3 14h18v5M7 14V9h6a4 4 0 0 1 4 4v1M3 19v2M21 19v2'/%3E%3C/svg%3E");
    }
    .st-key-_banos [role="slider"]::after {
        background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23101c26' stroke-width='2.4' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M4 12h16l-1.3 6.1A3 3 0 0 1 15.8 20H8.2a3 3 0 0 1-2.9-1.9L4 12Z'/%3E%3Cpath d='M6 12V6a3 3 0 0 1 5.8-1M8 20v2M16 20v2M4 12h16'/%3E%3C/svg%3E");
    }
    [data-testid="stSelectbox"] [data-baseweb="select"] > div { border: 2px solid var(--ink); border-radius: 10px; background: var(--paper); }
    [data-testid="stSelectbox"] [data-baseweb="select"] > div:focus-within { border-color: var(--ink); box-shadow: 3px 3px 0 var(--amber); }
    .st-key-workflow-capacity [data-testid="stSlider"] {
        padding: .8rem .75rem .35rem; border: 2px solid var(--ink); border-radius: 12px; background: var(--paper);
        transition: box-shadow .2s var(--motion-smooth), transform .2s var(--motion-smooth);
    }
    .st-key-workflow-capacity [data-testid="stSlider"]:hover { box-shadow: 3px 3px 0 var(--ink); transform: translate(-1px, -1px); }
    [data-testid="stExpander"] details { border: 2px solid var(--ink); border-radius: 12px; background: var(--paper); }
    [data-testid="stExpander"] summary { font-weight: 800; }
    .map-legend {
        display: flex; align-items: center; gap: .5rem; width: max-content; margin-top: .5rem; padding: .4rem .65rem;
        border: 2px solid var(--ink); border-radius: 999px; color: var(--ink); background: var(--paper);
        font-size: .73rem; font-weight: 700;
    }
    .map-legend-swatch { width: 14px; height: 14px; border: 2px solid var(--ink); border-radius: 4px; background: var(--amber); }

    /* ---------- Mapa ---------- */
    [data-testid="stCustomComponentV1"] iframe {
        border: 2px solid var(--ink) !important; border-radius: 14px !important; box-shadow: 7px 7px 0 var(--ink);
    }
    .st-key-workflow-map [data-testid="stCustomComponentV1"] { border: 0 !important; box-shadow: none; }

    /* ---------- Métricas, tablas y avisos ---------- */
    [data-testid="stMetricValue"] { color: var(--petrol); font-family: var(--display); font-weight: 400; }
    [data-testid="stMetricLabel"] p { color: var(--ink); font-weight: 800; text-transform: uppercase; font-size: .75rem; letter-spacing: .05em; }
    [data-testid="stMetric"] {
        padding: 1rem 1.1rem; border: 2px solid var(--ink); border-radius: 14px;
        background: var(--paper); box-shadow: var(--hard);
    }
    [data-testid="stDataFrame"] { border: 2px solid var(--ink); border-radius: 12px; overflow: hidden; }
    [data-testid="stAlert"] { border: 2px solid var(--ink); border-radius: 12px; }

    /* ---------- Animación ---------- */
    @keyframes workflow-step-enter {
        from { opacity: 0; transform: translate3d(0, 8px, 0); }
        to { opacity: 1; transform: translate3d(0, 0, 0); }
    }
    @keyframes zone-selection-confirm {
        from { opacity: 0; transform: translate3d(0, 5px, 0); }
        to { opacity: 1; transform: translate3d(0, 0, 0); }
    }
    .st-key-workflow-map, .st-key-workflow-form, .st-key-workflow-results,
    .st-key-workflow-results-content, .estimate-panel, .probability-list, .listing-art {
        animation: workflow-step-enter .58s var(--motion-smooth) both;
    }
    @media (max-width: 700px) {
        .block-container { padding: 1rem 1rem 2rem; }
        .hero { padding: 1.6rem; border-radius: 14px; box-shadow: 4px 4px 0 var(--ink); }
        .brand-tag { font-size: .66rem; }
        .listing-title { min-height: 0; }
        .estimate-copy { max-width: 78%; }
        .estimate-art { right: -.15rem; width: 38%; max-height: 82%; opacity: .5; }
        .form-intro { padding: 1rem 1.1rem; }
        .form-summary { align-items: flex-start; flex-direction: column; }
    }
    @media (prefers-reduced-motion: reduce) {
        .st-key-workflow-map, .st-key-workflow-form, .st-key-workflow-results,
        .st-key-workflow-results-content, .estimate-panel, .probability-list, .listing-art { animation: none; }
        .selected-zone { animation: none; }
        .st-key-workflow-capacity [data-testid="stSlider"],
        div.stButton > button, [data-testid="stLinkButton"] a,
        .st-key-workflow-results [data-testid="stButton"] button,
        .st-key-workflow-form-actions [data-testid="stButton"] button,
        [data-testid="stSlider"] [role="slider"] { transition: none !important; }
    }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def cargar():
    art = joblib.load(BASE / "modelo_knn.joblib")
    res = json.loads((BASE / "resultados.json").read_text(encoding="utf-8"))
    limites = json.loads((BASE / "alcaldias_cdmx.geojson").read_text(encoding="utf-8"))
    return art, res, limites


try:
    art, res, limites_alcaldias = cargar()
except FileNotFoundError:
    st.error("Falta el modelo entrenado. Ejecuta primero:  python train.py")
    st.stop()

modelo, cols, cortes, ref = art["modelo"], art["columnas"], art["cortes"], art["referencia"]
pre, knn = modelo.named_steps["pre"], modelo.named_steps["knn"]
c1, c2 = cortes
alcaldias = sorted(ref["neighbourhood_cleansed"].unique())
RANGOS = {"Bajo": f"hasta ${c1:,.0f}", "Medio": f"${c1:,.0f} a ${c2:,.0f}", "Alto": f"más de ${c2:,.0f}"}
TIPOS = {"Entire home/apt": "Casa o departamento completo", "Private room": "Cuarto privado",
         "Shared room": "Cuarto compartido", "Hotel room": "Habitación de hotel"}


# ---------------------------------------------------------------------------
# Etiquetas de alcaldía: el nombre llena el área, como el título del póster
# de "Digger". Cada línea se estira al ancho del mayor rectángulo que cabe
# dentro del polígono y el SVG queda anclado a coordenadas geográficas, así
# que crece y se encoge con el zoom.
# ---------------------------------------------------------------------------
class EtiquetaSvg(MacroElement):
    """SVG anclado a coordenadas geográficas. Cada letra se estira (en el
    navegador, midiendo la tinta real del glifo) hasta llenar su rectángulo."""

    _template = Template("""
        {% macro script(this, kwargs) %}
        (function () {
            var mapa_ = {{ this._parent.get_name() }};
            var datos = {{ this.datos_js }};
            var fuente = '"Archivo Black", "Arial Black", Impact, sans-serif';

            function construir() {
                if (!mapa_.getPane('etiquetas')) {
                    var panel_ = mapa_.createPane('etiquetas');
                    panel_.style.zIndex = 450;
                    panel_.style.pointerEvents = 'none';
                }
                var ns = 'http://www.w3.org/2000/svg';
                var svg = document.createElementNS(ns, 'svg');
                svg.setAttribute('xmlns', ns);
                svg.setAttribute('viewBox', '0 0 ' + datos.W + ' ' + datos.H);
                svg.setAttribute('preserveAspectRatio', 'none');
                svg.setAttribute('overflow', 'visible');

                var ctx = document.createElement('canvas').getContext('2d');
                ctx.font = '100px ' + fuente;

                var g = document.createElementNS(ns, 'g');
                g.setAttribute('fill', datos.color);
                g.setAttribute('stroke', '#101c26');
                g.setAttribute('stroke-width', '2.2');
                g.setAttribute('stroke-linejoin', 'round');
                g.setAttribute('paint-order', 'stroke');
                g.setAttribute('font-family', fuente);

                datos.letras.forEach(function (l) {
                    var m = ctx.measureText(l.c);
                    var izq = m.actualBoundingBoxLeft;
                    var ancho = izq + m.actualBoundingBoxRight;
                    var asc = m.actualBoundingBoxAscent;
                    var alto = asc + m.actualBoundingBoxDescent;
                    if (!(ancho > 0 && alto > 0)) { return; }
                    var sx = (l.x1 - l.x0) / ancho;
                    var sy = (l.y1 - l.y0) / alto;
                    var t = document.createElementNS(ns, 'text');
                    t.setAttribute('font-size', '100');
                    t.setAttribute('vector-effect', 'non-scaling-stroke');
                    t.setAttribute('transform',
                        'translate(' + (l.x0 + izq * sx) + ',' + (l.y0 + asc * sy) + ')' +
                        ' scale(' + sx + ',' + sy + ')');
                    t.textContent = l.c;
                    g.appendChild(t);
                });
                svg.appendChild(g);
                L.svgOverlay(svg, {{ this.bounds }},
                             {interactive: false, pane: 'etiquetas'}).addTo(mapa_);
            }

            if (document.fonts && document.fonts.load) {
                document.fonts.load('100px "Archivo Black"').then(construir, construir);
            } else {
                construir();
            }
        })();
        {% endmacro %}
    """)

    def __init__(self, datos, bounds):
        super().__init__()
        self._name = "EtiquetaSvg"
        self.datos_js = json.dumps(datos)
        self.bounds = json.dumps(bounds)


PESO_LETRA = {"I": .5, "J": .7, "L": .85, "1": .5, " ": .35, ".": .4,
              "M": 1.3, "W": 1.4}
# Cortes de sílaba al partir una palabra larga en dos líneas (legibilidad).
DIVISIONES = {
    "TLALPAN": "TLAL PAN", "IZTAPALAPA": "IZTA PALAPA", "XOCHIMILCO": "XOCHI MILCO",
    "CUAJIMALPA": "CUAJI MALPA", "AZCAPOTZALCO": "AZCAPOT ZALCO", "IZTACALCO": "IZTA CALCO",
    "TLÁHUAC": "TLÁ HUAC", "COYOACÁN": "COYO ACÁN", "CUAUHTÉMOC": "CUAUH TÉMOC",
    "VENUSTIANO": "VENUS TIANO", "OBREGÓN": "OBRE GÓN", "MORELOS": "MORE LOS",
}
# Colores que se alternan entre alcaldías vecinas para que sus nombres no se mezclen.
PALETA = ["#f5ecd9", "#e8b875", "#a9cbd3", "#e8a58d"]


def colorear_alcaldias(features):
    """Colorea las alcaldías con un coloreado voraz: vecinas (que comparten
    vértices) reciben colores distintos."""
    vertices = {
        f["properties"]["NOMGEO"]: {
            (round(x, 3), round(y, 3)) for x, y in f["geometry"]["coordinates"][0]
        }
        for f in features
    }
    colores = {}
    for nombre in sorted(vertices, key=lambda n: -len(vertices[n])):
        usados = {colores[o] for o in colores if vertices[nombre] & vertices[o]}
        colores[nombre] = next((c for c in PALETA if c not in usados), PALETA[0])
    return colores


def lineas_etiqueta(nombre):
    """'Gustavo A. Madero' -> ['GUSTAVO A.', 'MADERO']; une artículos con la palabra siguiente."""
    lineas = []
    for palabra in nombre.upper().split():
        if lineas and lineas[-1] in ("LA", "DE", "DEL"):
            lineas[-1] += " " + palabra
        elif lineas and palabra.endswith("."):
            lineas[-1] += " " + palabra
        else:
            lineas.append(palabra)
    return lineas


def dividir_lineas(lineas, proporcion, maximo=3.0):
    """Parte las líneas demasiado largas para la forma, para que las letras no
    queden como tiras delgadas. proporcion = alto / ancho del polígono."""
    lineas = list(lineas)
    while len(lineas) < 4:
        k = len(lineas)
        aspectos = [proporcion * len(linea) / k for linea in lineas]
        i = int(np.argmax(aspectos))
        if aspectos[i] <= maximo:
            break
        linea = lineas[i]
        if " " in linea:
            medio = len(linea) / 2
            pos = min((j for j, ch in enumerate(linea) if ch == " "),
                      key=lambda j: abs(j - medio))
            izq, der = linea[:pos], linea[pos + 1:]
        elif linea in DIVISIONES:
            izq, der = DIVISIONES[linea].split(" ", 1)
        else:
            corte = (len(linea) + 1) // 2
            izq, der = linea[:corte], linea[corte:]
        if len(izq) < 3 or len(der) < 3:
            break
        lineas[i:i + 1] = [izq, der]
    return lineas


def erosionar(mascara, pasos):
    """Encoge la máscara 'pasos' celdas, para que las letras no toquen el borde."""
    for _ in range(pasos):
        m = np.pad(mascara, 1)
        mascara = (mascara & m[:-2, 1:-1] & m[2:, 1:-1] & m[1:-1, :-2] & m[1:-1, 2:])
    return mascara


@st.cache_data(show_spinner=False)
def disposicion_letras(anillo, nombre, n=140):
    """Rectángulo de cada letra para que el nombre ocupe el área de la alcaldía.

    1. Rasteriza el polígono (y lo encoge un poco, para dejar aire en los bordes).
    2. Decide cuántas líneas usar (parte palabras largas en sílabas) y las
       reparte en bandas horizontales de igual área.
    3. En cada banda reparte el ancho entre las letras y, para cada una, toma
       el alto del polígono en su columna; las alturas extremas se recortan
       para que la palabra se lea de corrido.
    """
    pts = np.array(anillo)
    k = math.cos(math.radians(pts[:, 1].mean()))
    xmin, xmax = pts[:, 0].min(), pts[:, 0].max()
    ymin, ymax = pts[:, 1].min(), pts[:, 1].max()
    dx, dy = (xmax - xmin) / n, (ymax - ymin) / n
    X, Y = np.meshgrid(xmin + dx * (np.arange(n) + .5), ymax - dy * (np.arange(n) + .5))

    dentro = np.zeros(X.shape, bool)             # fila 0 = norte
    for (a, b), (c, d) in zip(pts[:-1], pts[1:]):
        if b == d:
            continue
        cruza = (b > Y) != (d > Y)
        dentro ^= cruza & (X < a + (Y - b) * (c - a) / (d - b))

    for pasos in (3, 2, 1, 0):                   # el mayor margen que no vacíe la forma
        erosion = erosionar(dentro, pasos)
        if erosion.sum() >= .55 * dentro.sum():
            dentro = erosion
            break

    escala = 1000 / ((xmax - xmin) * k)
    ancho_celda = 1000 / n                       # unidades del viewBox
    alto_celda = dy * escala
    alto_total = (ymax - ymin) * escala

    filas_ok = np.where(dentro.any(axis=1))[0]
    cols_ok = np.where(dentro.any(axis=0))[0]
    proporcion = ((filas_ok[-1] - filas_ok[0] + 1) * alto_celda) / (
        (cols_ok[-1] - cols_ok[0] + 1) * ancho_celda)

    lineas = dividir_lineas(lineas_etiqueta(nombre), proporcion)
    acumulado = np.cumsum(dentro.sum(axis=1).astype(float))
    cortes = [0]
    for i in range(1, len(lineas)):
        cortes.append(int(np.searchsorted(acumulado, acumulado[-1] * i / len(lineas))))
    cortes.append(n)

    letras = []
    for linea, r0, r1 in zip(lineas, cortes[:-1], cortes[1:]):
        banda = dentro[r0:r1]
        if r1 <= r0 or not banda.any():
            continue
        por_columna = banda.sum(axis=0)
        columnas = np.where(por_columna >= .2 * por_columna.max())[0]
        c0, c1_ = columnas[0], columnas[-1] + 1

        pesos = [PESO_LETRA.get(ch, 1.0) for ch in linea]
        ancho_slot = (c1_ - c0) / sum(pesos)

        celdas, pos = [], float(c0)
        for ch, peso in zip(linea, pesos):
            a, b = pos, pos + peso * ancho_slot
            pos = b
            if ch == " ":
                continue
            i0 = int(math.floor(a))
            i1 = max(i0 + 1, int(math.ceil(b)))
            frac = banda[:, i0:i1].mean(axis=1)
            filas = np.where(frac >= .5)[0]
            if not len(filas):
                filas = np.where(frac > 0)[0]
            if not len(filas):
                continue
            celdas.append([ch, a, b, float(filas[0]), float(filas[-1] + 1)])

        if not celdas:
            continue
        mediana = float(np.median([f - t for _, _, _, t, f in celdas]))
        for fila in celdas:                      # alturas parejas dentro de la palabra
            alto = fila[4] - fila[3]
            tope = 1.4 * mediana
            if alto > tope:
                centro = (fila[3] + fila[4]) / 2
                fila[3], fila[4] = centro - tope / 2, centro + tope / 2
            minimo = max(.3 * (r1 - r0), .6 * mediana)
            if fila[4] - fila[3] < minimo:
                centro = (fila[3] + fila[4]) / 2
                fila[3], fila[4] = centro - minimo / 2, centro + minimo / 2

        for ch, a, b, arriba, abajo in celdas:
            margen = .11 * (b - a) * ancho_celda  # aire entre letras
            y0 = (r0 + arriba) * alto_celda + alto_celda * .5
            y1 = (r0 + abajo) * alto_celda - alto_celda * .5
            if ch == ".":                        # punto: cuadrito al pie de la línea
                lado = min(y1 - y0, (b - a) * ancho_celda) * .35
                y0 = y1 - lado
            letras.append({
                "c": ch,
                "x0": round(float(a * ancho_celda + margen), 2),
                "x1": round(float(b * ancho_celda - margen), 2),
                "y0": round(float(y0), 2), "y1": round(float(y1), 2),
            })

    datos = {"W": 1000, "H": round(float(alto_total), 2), "letras": letras}
    return datos, [[float(ymin), float(xmin)], [float(ymax), float(xmax)]]


def actualizar_seleccion_mapa():
    evento = st.session_state.get("mapa_alcaldias", {})
    nombre = evento.get("last_object_clicked_tooltip")
    punto = evento.get("last_object_clicked")
    if nombre not in alcaldias:
        return

    if punto and "lat" in punto and "lng" in punto:
        firma_clic = (nombre, round(float(punto["lat"]), 5), round(float(punto["lng"]), 5))
    else:
        firma_clic = (nombre,)
    if firma_clic == st.session_state.get("_ultimo_clic_mapa"):
        return

    st.session_state["_ultimo_clic_mapa"] = firma_clic
    st.session_state["_alcaldia_seleccionada"] = nombre
    st.session_state["_alcaldia_widget"] = nombre
    st.session_state["_zona_confirmada"] = True


st.markdown(f"""
<div class="brand-bar">
    <div class="brand-name">CASA<span style="color:var(--salmon)">.</span>ESTUDIO</div>
    <div class="brand-tag">Tu mercado, más claro</div>
</div>
<section class="hero">
    <div class="hero-kicker">✦ Inteligencia de mercado · Ciudad de México</div>
    <h1>El precio correcto <span class="hl">cambia todo.</span></h1>
    <p>Descubre cuánto cobrar por noche, con una estimación basada en alojamientos parecidos al tuyo.
    Menos intuición. Mejores decisiones.</p>
    <div class="hero-proof">
        <span><strong>{len(alcaldias)}</strong> alcaldías</span>
        <span><strong>{len(ref):,}</strong> alojamientos de referencia</span>
        <span>Estimación personalizada en segundos</span>
    </div>
</section>
""", unsafe_allow_html=True)
tab1, tab2 = st.tabs(["Estimar precio", "Cómo funciona"])

with tab1:
    if "_zona_confirmada" not in st.session_state:
        st.session_state["_zona_confirmada"] = False
    alcaldia = st.session_state.get("_alcaldia_seleccionada")
    if alcaldia not in alcaldias:
        alcaldia = None
    if not st.session_state["_zona_confirmada"]:
        alcaldia = None

    resultado = st.session_state.get("resultado_estimacion")
    mostrar_resultados = bool(
        st.session_state.get("_mostrar_resultados")
        and resultado
        and resultado["firma"][0] == alcaldia
    )

    if mostrar_resultados:
        alcaldia, tipo, capacidad, habitaciones, banos, servicios_guardados = resultado["firma"]
        serv = dict(servicios_guardados)
        boton = False
        with st.container(key="workflow-results"):
            editar, cambiar, _ = st.columns([1.25, 1.35, 6], gap="small")
            with editar:
                if st.button("← Editar datos", key="editar_estimacion", use_container_width=False):
                    st.session_state["_mostrar_resultados"] = False
                    st.rerun()
            with cambiar:
                if st.button("Cambiar zona", key="cambiar_zona_resultados", use_container_width=False):
                    st.session_state["_zona_confirmada"] = False
                    st.session_state["_mostrar_resultados"] = False
                    st.rerun()
    elif alcaldia is None:
        st.markdown('<div class="section-heading">1 · Elige la zona</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="map-hint">Toca el área de una alcaldía para seleccionarla; '
            'después el mapa dará paso al formulario.</div>',
            unsafe_allow_html=True,
        )
        mapa = folium.Map(
            location=(19.38, -99.13),
            zoom_start=11.5,
            zoom_snap=.5,
            min_zoom=10,
            max_zoom=14,
            min_lat=19.14,
            max_lat=19.58,
            min_lon=-99.37,
            max_lon=-98.94,
            max_bounds=True,
            tiles=None,
            control_scale=True,
            prefer_canvas=True,
        )
        folium.TileLayer(
            tiles=(
                "https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/"
                "World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}"
            ),
            attr="Tiles &copy; Esri, HERE, Garmin, OpenStreetMap contributors",
            name="Mapa nocturno",
            overlay=False,
            control=False,
        ).add_to(mapa)
        mapa.get_root().header.add_child(
            Element("""
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet"
      href="https://fonts.googleapis.com/css2?family=Archivo+Black&display=swap">
<style>
    .leaflet-container {
        background: #1d3040;
        font-family: Inter, ui-sans-serif, system-ui, sans-serif;
    }
    /* el mapa base se tiñe hacia el azul petróleo del resto de la página */
    .leaflet-tile-pane {
        filter: sepia(.55) hue-rotate(175deg) saturate(1.25) brightness(.8) contrast(1.05);
    }
    .leaflet-overlay-pane path {
        filter: drop-shadow(0 0 2px rgba(16, 28, 38, .85));
        transition: filter .2s ease, fill-opacity .2s ease;
    }
    .leaflet-overlay-pane path:hover {
        filter: drop-shadow(0 0 7px rgba(232, 184, 117, .95));
        fill-opacity: .3 !important;
    }
    .leaflet-tooltip { box-shadow: 3px 3px 0 #101c26; }
    .leaflet-control-zoom { border: 2px solid #101c26 !important; box-shadow: 3px 3px 0 #101c26; }
    .leaflet-control-zoom a {
        border-color: #101c26 !important;
        color: #101c26 !important;
        background: #e8b875 !important;
        font-weight: 800;
    }
    .leaflet-control-scale-line {
        border: 2px solid #f5ecd9;
        border-top: 0;
        color: #f5ecd9;
        background: rgba(16, 28, 38, .75);
        font-weight: 700;
    }
    .leaflet-control-attribution {
        color: #f5ecd9;
        background: rgba(16, 28, 38, .8) !important;
    }
    .leaflet-control-attribution a {
        color: #e8b875 !important;
    }
</style>
""")
        )
        # 1) polígonos (interactivos)
        for feature in limites_alcaldias["features"]:
            nombre_alcaldia = feature["properties"]["NOMGEO"]
            coordenadas = feature["geometry"]["coordinates"]
            anillos = [
                [(latitud, longitud) for longitud, latitud in anillo]
                for anillo in coordenadas
            ]
            folium.Polygon(
                locations=anillos,
                color="#f5ecd9",
                weight=1.6,
                opacity=.55,
                fill=True,
                fill_color="#3d6678",
                fill_opacity=.2,
                tooltip=folium.Tooltip(
                    nombre_alcaldia,
                    sticky=True,
                    style=(
                        "font-family: 'Archivo Black', Impact, sans-serif; "
                        "font-size: 12px; letter-spacing: .02em; "
                        "text-transform: uppercase; color: #101c26; "
                        "background: #e8b875; border: 2px solid #101c26; "
                        "border-radius: 6px;"
                    ),
                ),
                smooth_factor=2.0,
            ).add_to(mapa)

        colores_alcaldia = colorear_alcaldias(limites_alcaldias["features"])
        # 2) etiquetas encima de todos los polígonos (panel propio, sin clics)
        for feature in limites_alcaldias["features"]:
            nombre_alcaldia = feature["properties"]["NOMGEO"]
            anillo = feature["geometry"]["coordinates"][0]
            datos_letras, limites_letras = disposicion_letras(anillo, nombre_alcaldia)
            datos_letras["color"] = colores_alcaldia[nombre_alcaldia]
            EtiquetaSvg(datos_letras, limites_letras).add_to(mapa)

        with st.container(key="workflow-map"):
            st_folium(
                mapa,
                height=680,
                width=None,
                use_container_width=True,
                returned_objects=[
                    "last_object_clicked",
                    "last_object_clicked_tooltip",
                ],
                key="mapa_alcaldias",
                on_change=actualizar_seleccion_mapa,
            )
        st.info("Selecciona una alcaldía en el mapa para continuar con la estimación.")
        tipo = list(TIPOS)[0]
        capacidad, habitaciones, banos = 2, 1, 1.0
        serv = {nombre: int(nombre in ("wifi", "cocina")) for nombre in SERVICIOS}
        boton = False
    else:
        with st.container(border=True, key="workflow-form"):
            st.markdown(
                '<div class="form-intro">'
                '<div class="form-intro-meta">'
                '<span class="form-intro-kicker">PERSONALIZA TU ESTIMACIÓN</span>'
                '<span class="form-intro-step">PASO 02 / 02</span>'
                '</div>'
                '<div class="form-intro-title">Tu espacio, en contexto.</div>'
                '<div class="form-intro-copy">'
                f'<span class="form-intro-zone">{html.escape(alcaldia)}</span>'
                'Cuéntanos algunos detalles para encontrar alojamientos parecidos.'
                '</div>'
                '<div class="form-progress"><span></span><span></span></div>'
                '</div>',
                unsafe_allow_html=True,
            )
            with st.container(key="workflow-form-actions"):
                if st.button("← Cambiar zona", key="cambiar_zona"):
                    st.session_state["_zona_confirmada"] = False
                    st.session_state["_mostrar_resultados"] = False
                    st.rerun()
            datos_guardados = st.session_state.get("_datos_formulario", {})
            if resultado and not datos_guardados:
                firma_guardada = resultado["firma"]
                datos_guardados = {
                    "alcaldia": firma_guardada[0],
                    "tipo": firma_guardada[1],
                    "capacidad": firma_guardada[2],
                    "habitaciones": firma_guardada[3],
                    "banos": firma_guardada[4],
                    "servicios": dict(firma_guardada[5]),
                }
            if "_alcaldia_widget" not in st.session_state:
                st.session_state["_alcaldia_widget"] = datos_guardados.get("alcaldia", alcaldia)
            if "_tipo_alojamiento" not in st.session_state:
                st.session_state["_tipo_alojamiento"] = datos_guardados.get("tipo", list(TIPOS)[0])
            if "_capacidad" not in st.session_state:
                st.session_state["_capacidad"] = datos_guardados.get("capacidad", 2)
            if "_habitaciones" not in st.session_state:
                st.session_state["_habitaciones"] = datos_guardados.get("habitaciones", 1)
            if "_banos" not in st.session_state:
                st.session_state["_banos"] = datos_guardados.get("banos", 1.0)
            for nombre in SERVICIOS:
                key = f"servicio_{nombre}"
                if key not in st.session_state:
                    st.session_state[key] = datos_guardados.get(
                        "servicios", {}
                    ).get(nombre, int(nombre in ("wifi", "cocina")))
            st.markdown(
                '<div class="form-section-heading">'
                '<span class="form-section-index">01</span>'
                '<span>Zona y tipo de alojamiento</span></div>',
                unsafe_allow_html=True,
            )
            zona_col, tipo_col = st.columns(2, gap="medium")
            with zona_col:
                alcaldia = st.selectbox(
                    "Alcaldía",
                    alcaldias,
                    help="También puedes cambiar la zona tocando su área en el mapa.",
                    key="_alcaldia_widget",
                )
            st.session_state["_alcaldia_seleccionada"] = alcaldia
            with tipo_col:
                tipo = st.selectbox(
                    "Tipo de alojamiento",
                    list(TIPOS),
                    format_func=TIPOS.get,
                    key="_tipo_alojamiento",
                )
            st.markdown(
                '<div class="form-section-heading">'
                '<span class="form-section-index">02</span>'
                '<span>Capacidad de tu espacio</span></div>',
                unsafe_allow_html=True,
            )
            with st.container(key="workflow-capacity"):
                capacidad_col, habitaciones_col, banos_col = st.columns(3, gap="small")
                with capacidad_col:
                    capacidad = st.slider(
                        "Huéspedes", min_value=1, max_value=16, step=1, key="_capacidad"
                    )
                with habitaciones_col:
                    habitaciones = st.slider(
                        "Habitaciones", min_value=0, max_value=10, step=1, key="_habitaciones"
                    )
                with banos_col:
                    banos = st.slider(
                        "Baños", min_value=0.5, max_value=8.0, step=0.5, key="_banos"
                    )
            with st.expander("Servicios y equipamiento", expanded=False):
                serv = {}
                servicios_lista = list(SERVICIOS)
                serv_col1, serv_col2 = st.columns(2)
                for i, nombre in enumerate(servicios_lista):
                    columna = serv_col1 if i % 2 == 0 else serv_col2
                    with columna:
                        serv[nombre] = int(st.checkbox(
                            nombre.replace("_", " ").capitalize(),
                            key=f"servicio_{nombre}",
                        ))
            servicios_activos = sum(serv.values())
            detalle_espacio = (
                f"{capacidad} huésped{'es' if capacidad != 1 else ''} · "
                f"{habitaciones} habitación{'es' if habitaciones != 1 else ''} · "
                f"{banos:g} baño{'s' if banos != 1 else ''}"
            )
            etiqueta_servicios = (
                f"{servicios_activos} servicio"
                f"{'s' if servicios_activos != 1 else ''}"
            )
            st.markdown(
                '<div class="form-summary">'
                '<div><span class="form-summary-label">Tu configuración</span>'
                f'<span class="form-summary-details">{detalle_espacio}</span></div>'
                f'<span class="form-summary-extras">{etiqueta_servicios}</span>'
                '</div>',
                unsafe_allow_html=True,
            )
            st.session_state["_datos_formulario"] = {
                "alcaldia": alcaldia,
                "tipo": tipo,
                "capacidad": int(capacidad),
                "habitaciones": int(habitaciones),
                "banos": float(banos),
                "servicios": serv.copy(),
            }
            boton = st.button(
                "Estimar rango de precio",
                type="primary",
                use_container_width=True,
            )

    firma_actual = (
        alcaldia,
        tipo,
        int(capacidad),
        int(habitaciones),
        float(banos),
        tuple((nombre, serv[nombre]) for nombre in SERVICIOS),
    )
    if boton:
        st.session_state["_datos_formulario"] = {
            "alcaldia": alcaldia,
            "tipo": tipo,
            "capacidad": int(capacidad),
            "habitaciones": int(habitaciones),
            "banos": float(banos),
            "servicios": serv.copy(),
        }
        fila = {"neighbourhood_cleansed": alcaldia, "room_type": tipo, "accommodates": capacidad,
                "bedrooms": habitaciones, "bathrooms": banos, **serv}
        zona = ref[ref["neighbourhood_cleansed"] == alcaldia]
        fila["latitude"], fila["longitude"] = zona["latitude"].mean(), zona["longitude"].mean()
        X = pd.DataFrame([fila])[cols]

        proba = modelo.predict_proba(X)[0]
        clases = list(modelo.classes_)
        categoria = clases[proba.argmax()]
        dist, idx = knn.kneighbors(pre.transform(X))
        vec = ref.iloc[idx[0]].copy()
        vec["distancia"] = dist[0].round(3)
        precios = vec["price_mxn"].dropna()
        st.session_state["resultado_estimacion"] = {
            "firma": firma_actual,
            "categoria": categoria,
            "probabilidades": {c: float(proba[clases.index(c)]) for c in CLASES},
            "anuncios": vec,
            "anuncios_zona": int(len(zona)),
            "mediana": float(precios.median()),
            "minimo": float(precios.quantile(0.25)),
            "maximo": float(precios.quantile(0.75)),
        }
        st.session_state["_mostrar_resultados"] = True
        st.rerun()

    if resultado and resultado["firma"] == firma_actual and mostrar_resultados:
        with st.container(key="workflow-results-content"):
            st.markdown('<div class="section-heading">Tu estimación de precio</div>', unsafe_allow_html=True)
            st.caption(f"Estimación para {TIPOS[tipo].lower()} en {alcaldia}.")
        izquierda, derecha = st.columns([1.2, 0.8], gap="large")
        with izquierda:
            st.markdown(f"""
            <section class="estimate-panel">
                <div class="estimate-copy">
                    <div class="estimate-kicker">Precio orientativo por noche</div>
                    <div class="estimate-category">Categoría {resultado['categoria']}</div>
                    <div class="estimate-price">${resultado['mediana']:,.0f}
                    <span style="font-size:1rem;font-weight:550">MXN</span></div>
                    <div class="estimate-range">Rango habitual entre anuncios similares:<br>
                    <strong>${resultado['minimo']:,.0f} – ${resultado['maximo']:,.0f} MXN</strong></div>
                </div>
                <img class="estimate-art" src="data:image/svg+xml;base64,{ESTIMATE_ART}"
                     alt="Ilustración colorida de alojamientos de la Ciudad de México">
            </section>
            """, unsafe_allow_html=True)
            st.caption(
                f"Categoría {resultado['categoria']}: {RANGOS[resultado['categoria']]} MXN. "
                "La mediana y el rango se calculan con anuncios comparables."
            )
        with derecha:
            st.markdown('<div class="section-heading">Probabilidad por categoría</div>', unsafe_allow_html=True)
            colores_categoria = {"Bajo": "#a9cbd3", "Medio": "#e8b875", "Alto": "#e8a58d"}
            filas_probabilidad = []
            for clase in CLASES:
                valor = resultado["probabilidades"][clase]
                color = colores_categoria[clase]
                filas_probabilidad.append(
                    f'<div><div class="probability-head"><span>{clase}</span>'
                    f'<span>{valor:.0%}</span></div>'
                    f'<div class="probability-track"><div class="probability-fill" '
                    f'style="width:{valor:.1%};background:{color}"></div></div></div>'
                )
            st.markdown(
                '<div class="probability-list">' + "".join(filas_probabilidad) + '</div>',
                unsafe_allow_html=True,
            )

        anuncios_similares = resultado["anuncios"]
        st.markdown(
            f'<div class="section-heading">Anuncios similares <span style="color:#667586;font-size:.85rem;font-weight:500">· '
            f'{len(anuncios_similares)} referencias del modelo</span></div>',
            unsafe_allow_html=True,
        )
        st.caption("Compara precios y características; abre cualquier anuncio para consultar sus detalles.")
        if resultado["anuncios_zona"] < 50:
            st.warning("Hay pocos anuncios de referencia en esta alcaldía; toma la estimación con cautela.")

        tarjetas = anuncios_similares.head(6).reset_index(drop=True)
        arte_tarjeta = {
            "Entire home/apt": ("entire", "⌂", "Espacio completo"),
            "Private room": ("private", "▣", "Cuarto privado"),
            "Shared room": ("shared", "◇", "Cuarto compartido"),
            "Hotel room": ("hotel", "✦", "Habitación de hotel"),
        }
        for inicio in range(0, len(tarjetas), 3):
            columnas_tarjetas = st.columns(3, gap="medium")
            for columna, (_, anuncio) in zip(
                columnas_tarjetas,
                tarjetas.iloc[inicio:inicio + 3].iterrows(),
            ):
                with columna:
                    with st.container(border=True):
                        estilo, icono, etiqueta = arte_tarjeta.get(
                            anuncio["room_type"],
                            ("entire", "⌂", "Alojamiento"),
                        )
                        tipo_anuncio = html.escape(
                            str(TIPOS.get(anuncio["room_type"], anuncio["room_type"]))
                        )
                        habitaciones_anuncio = anuncio["bedrooms"]
                        habitaciones_texto = (
                            "Habitación sin especificar"
                            if pd.isna(habitaciones_anuncio)
                            else f"{habitaciones_anuncio:g} habitación(es)"
                        )
                        st.markdown(
                            f'<div class="listing-art {estilo}">'
                            f'<span class="listing-art-label">{html.escape(etiqueta)}</span>'
                            f'<span class="listing-art-icon">{icono}</span></div>'
                            f'<div class="listing-location">'
                            f'{html.escape(str(anuncio["neighbourhood_cleansed"]))}</div>'
                            f'<div class="listing-title">{html.escape(str(anuncio["name"]))}</div>'
                            f'<div class="listing-price">${anuncio["price_mxn"]:,.0f} '
                            '<span>MXN / noche</span></div>'
                            f'<div class="listing-meta">{tipo_anuncio}<br>'
                            f'{int(anuncio["accommodates"])} huéspedes · {habitaciones_texto}</div>',
                            unsafe_allow_html=True,
                        )
                        st.link_button(
                            "Ver anuncio",
                            anuncio["listing_url"],
                            use_container_width=True,
                        )

        with st.expander("Ver dónde están los anuncios similares"):
            st.map(
                anuncios_similares.rename(
                    columns={"latitude": "lat", "longitude": "lon"}
                )[["lat", "lon"]]
            )
    elif alcaldia is not None:
        st.info("Completa las opciones y selecciona **Estimar rango de precio** para ver el resultado y comparar anuncios.")

with tab2:
    k = res["knn"]
    a, b = res["referencia_a_clase_mas_frecuente"], res["referencia_b_moda_por_alcaldia_y_tipo"]
    vecinos = modelo.named_steps["knn"].n_neighbors
    st.markdown(
        '<div class="section-heading">Qué hay detrás de tu estimación</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        "La herramienta combina las características de tu alojamiento con anuncios "
        "de referencia de la Ciudad de México. El resultado es orientativo: no es una "
        "cotización garantizada ni sustituye el análisis de cada propiedad."
    )

    paso1, paso2, paso3 = st.columns(3, gap="medium")
    with paso1:
        with st.container(border=True):
            st.markdown("**1 · Describes el alojamiento**")
            st.write(
                "Se consideran alcaldía, tipo de espacio, huéspedes, habitaciones, "
                "baños y servicios seleccionados, como wifi, cocina o estacionamiento."
            )
    with paso2:
        with st.container(border=True):
            st.markdown("**2 · Buscamos anuncios parecidos**")
            st.write(
                f"El modelo KNN compara esas características y la ubicación con "
                f"**{vecinos} anuncios cercanos** del conjunto de entrenamiento. "
                "Se escalan las variables numéricas, se completan datos faltantes "
                "con la mediana y se codifican las categorías para compararlas."
            )
    with paso3:
        with st.container(border=True):
            st.markdown("**3 · Calculamos una referencia**")
            st.write(
                "El modelo estima la probabilidad de cada categoría. El precio que "
                "ves es la mediana de los anuncios similares; el rango muestra sus "
                "percentiles 25 y 75."
            )

    st.markdown(
        '<div class="section-heading">Cómo interpretar las categorías</div>',
        unsafe_allow_html=True,
    )
    st.write(
        f"Las etiquetas se definieron con terciles de los precios del entrenamiento: "
        f"Bajo, hasta ${c1:,.0f} MXN; Medio, de  ${c1:,.0f} a "
        f"${c2:,.0f} MXN; y Alto, por encima de ${c2:,.0f} MXN por noche. "
        "Son rangos relativos al conjunto de datos, no tarifas recomendadas."
    )

    st.markdown(
        '<div class="section-heading">Datos y variables</div>',
        unsafe_allow_html=True,
    )
    d1, d2, d3 = st.columns(3)
    d1.metric("Anuncios con precio válido", f"{res['n_total']:,}")
    d2.metric("Usados para entrenar", f"{res['n_train']:,}")
    d3.metric("Reservados para evaluación", f"{res['n_test']:,}")
    st.caption(
        f"Se excluyeron del entrenamiento y la evaluación los precios por encima "
        f"del percentil 99 "
        f"(${res['tope_precio_mxn']:,.0f} MXN) para reducir el efecto de valores "
        "extremos. El modelo usa características del alojamiento y, para esta "
        "versión, también ubicación. La ubicación se aproxima con las coordenadas "
        "promedio de los anuncios de cada alcaldía; no se utiliza una dirección exacta."
    )
    st.markdown(
        "**Variables consideradas:** alcaldía y tipo de alojamiento; capacidad, "
        "habitaciones y baños; disponibilidad de servicios; y coordenadas geográficas."
    )

    st.markdown(
        '<div class="section-heading">Rendimiento del modelo</div>',
        unsafe_allow_html=True,
    )
    m1, m2, m3 = st.columns(3)
    m1.metric("Exactitud", f"{k['exactitud']:.1%}")
    m2.metric("F1 macro", f"{k['f1_macro']:.1%}")
    m3.metric("Evaluación", f"{res['n_test']:,} anuncios")
    st.caption(
        f"Los parámetros se eligieron con validación cruzada estratificada de 5 "
        f"partes (F1 macro: {res['f1_macro_cv']:.1%}) y se evaluaron en anuncios "
        "separados que no participaron en el entrenamiento. "
        "La exactitud es la proporción de categorías acertadas; el F1 macro resume "
        "el desempeño de Bajo, Medio y Alto dando el mismo peso a cada categoría."
    )
    comp = pd.DataFrame(
        {
            "Exactitud": [k["exactitud"], b["exactitud"], a["exactitud"]],
            "F1 macro": [k["f1_macro"], b["f1_macro"], a["f1_macro"]],
        },
        index=[
            "KNN (este estimador)",
            "Referencia: moda por alcaldía y tipo",
            "Referencia: clase más frecuente",
        ],
    )
    st.dataframe(comp.style.format("{:.1%}"), use_container_width=True)
    st.caption(
        "La comparación ayuda a poner el resultado en contexto; no implica que el "
        "modelo prediga correctamente todos los anuncios o todas las zonas."
    )

    mc = res["matriz_confusion"]
    st.markdown(
        '<div class="section-heading">Matriz de confusión '
        '<span style="color:#64748b;font-size:.85rem;font-weight:500">'
        '· filas: categoría real, columnas: predicha</span></div>',
        unsafe_allow_html=True,
    )
    st.dataframe(pd.DataFrame(mc["valores"], index=mc["etiquetas"], columns=mc["etiquetas"]),
                 use_container_width=True)
    st.caption(
        "Cada celda indica cuántos anuncios de una categoría real fueron clasificados "
        "en cada categoría. Los errores entre categorías contiguas son más frecuentes "
        "que confundir directamente Bajo con Alto."
    )

    st.markdown(
        '<div class="section-heading">Resultados por alcaldía</div>',
        unsafe_allow_html=True,
    )
    exactitud_zona = pd.DataFrame(res["exactitud_por_alcaldia"]).T.rename(
        columns={"n": "Anuncios evaluados", "exactitud": "Exactitud"}
    )
    st.dataframe(
        exactitud_zona.style.format({"Exactitud": "{:.1%}"}),
        use_container_width=True,
    )
    st.caption(
        "Estas cifras describen el conjunto de prueba, no una garantía para una "
        "estimación individual. En alcaldías con pocos anuncios evaluados, la "
        "exactitud puede variar mucho."
    )

    with st.expander("Alcance y limitaciones"):
        st.markdown(
            "- Los precios y la disponibilidad cambian con la temporada, la demanda "
            "y las condiciones de cada anuncio.\n"
            "- El conjunto de datos es una fotografía del mercado; no representa "
            "necesariamente los precios vigentes al momento de consultar.\n"
            "- No se incorporan todos los factores que pueden afectar el valor, como "
            "calidad, estado, ubicación a nivel de colonia, eventos, impuestos o "
            "cargos adicionales.\n"
            "- La estimación sirve como referencia para comparar; revisa anuncios "
            "actuales y las reglas aplicables antes de fijar un precio."
        )