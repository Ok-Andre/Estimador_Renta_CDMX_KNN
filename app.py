"""Interfaz Streamlit (RF04, RF05, RF06, RF07).  Ejecutar:  streamlit run app.py"""
import base64
import html
import json
from pathlib import Path

import joblib
import folium
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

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
    :root {
        --ink: #222044;
        --muted: #74738d;
        --brand: #6554e8;
        --brand-dark: #4a3bc5;
        --accent: #c9f36b;
        --coral: #ff8e72;
        --line: #e9e7f2;
        --surface: #ffffff;
    }
    [data-testid="stAppViewContainer"] { background: #f7f7fc; color: var(--ink); }
    [data-testid="stHeader"] { background: transparent; }
    .block-container { max-width: 1440px; padding-top: 1.5rem; padding-bottom: 4rem; }
    [data-testid="stSidebar"] { background: var(--surface); border-right: 1px solid var(--line); }
    [data-testid="stSidebar"] > div:first-child { padding-top: 1.4rem; }
    h1, h2, h3, h4 { color: var(--ink); letter-spacing: -.035em; }
    h1 { font-size: clamp(2rem, 3.2vw, 2.8rem) !important; }
    [data-testid="stCaptionContainer"] p,
    [data-testid="stMarkdownContainer"] p { color: var(--muted); }
    .hero {
        position: relative;
        overflow: hidden;
        padding: clamp(2rem, 5vw, 4rem);
        margin: 0 0 1.5rem;
        border: 0;
        border-radius: 28px;
        color: #fff;
        background:
            radial-gradient(ellipse at 86% 20%, rgba(201, 243, 107, .24), transparent 30%),
            radial-gradient(ellipse at 100% 100%, rgba(255, 142, 114, .28), transparent 34%),
            linear-gradient(120deg, #24204f 0%, #39317d 57%, #5849c3 100%);
        box-shadow: 0 18px 48px rgba(48, 39, 117, .2);
    }
    .hero-kicker {
        display: inline-flex;
        align-items: center;
        margin-bottom: .7rem;
        padding: .42rem .75rem;
        border: 1px solid rgba(201, 243, 107, .3);
        border-radius: 999px;
        color: var(--accent);
        background: rgba(201, 243, 107, .1);
        font-size: .75rem;
        font-weight: 750;
        letter-spacing: .08em;
    }
    .hero h1 {
        max-width: 780px;
        margin: .35rem 0 .7rem;
        color: #fff;
        font-size: clamp(2.35rem, 5vw, 4.25rem) !important;
        line-height: 1.02;
        letter-spacing: -.06em;
    }
    .hero p { max-width: 620px; margin: 0; color: rgba(255,255,255,.78); font-size: 1.05rem; line-height: 1.7; }
    .hero-proof {
        display: flex;
        flex-wrap: wrap;
        gap: .6rem;
        margin-top: 1.55rem;
    }
    .hero-proof span {
        padding: .48rem .75rem;
        border: 1px solid rgba(255,255,255,.18);
        border-radius: 999px;
        color: rgba(255,255,255,.9);
        background: rgba(255,255,255,.08);
        font-size: .78rem;
        font-weight: 650;
    }
    .hero-proof strong { color: var(--accent); }
    .brand-bar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin: .2rem .2rem 1rem;
        color: var(--ink);
    }
    .brand-name { font-size: 1.05rem; font-weight: 850; letter-spacing: -.04em; }
    .brand-tag {
        padding: .42rem .72rem;
        border: 1px solid var(--line);
        border-radius: 999px;
        color: var(--brand);
        background: #fff;
        font-size: .78rem;
        font-weight: 600;
    }
    .section-heading {
        margin: 1.2rem 0 .65rem;
        color: var(--ink);
        font-size: 1.32rem;
        font-weight: 780;
        letter-spacing: -.04em;
    }
    .map-hint {
        margin: -.3rem 0 .9rem;
        color: var(--muted);
        font-size: .88rem;
    }
    .selected-zone {
        display: inline-flex;
        align-items: center;
        margin: 0 .12rem;
        padding: .2rem .62rem;
        border: 1px solid rgba(101,84,232,.16);
        border-radius: 999px;
        color: #fff;
        background: var(--brand);
        font-size: .83rem;
        font-weight: 750;
        vertical-align: middle;
        box-shadow: 0 5px 14px rgba(101,84,232,.2);
        animation: zone-selection-confirm .85s cubic-bezier(.16,1,.3,1) .12s both;
    }
    .estimate-panel {
        position: relative;
        overflow: hidden;
        padding: 1.65rem 1.8rem;
        margin: .75rem 0 1.4rem;
        border: 1px solid #ded9ff;
        border-radius: 22px;
        background:
            radial-gradient(circle at 100% 0%, rgba(201, 243, 107, .42), transparent 36%),
            linear-gradient(130deg, #fff 0%, #f1efff 100%);
        box-shadow: 0 12px 30px rgba(78, 62, 187, .08);
    }
    .estimate-copy { position: relative; z-index: 1; max-width: 68%; }
    .estimate-art {
        position: absolute;
        right: .6rem;
        bottom: -.15rem;
        width: 34%;
        max-height: 100%;
        object-fit: contain;
        object-position: right bottom;
        filter: drop-shadow(0 10px 12px rgba(49, 39, 130, .12));
        pointer-events: none;
    }
    .estimate-kicker {
        margin-bottom: .35rem;
        color: var(--brand);
        font-size: .78rem;
        font-weight: 750;
        letter-spacing: .1em;
        text-transform: uppercase;
    }
    .estimate-category {
        margin: 0 0 .25rem;
        color: var(--ink);
        font-size: 1.95rem;
        font-weight: 800;
        letter-spacing: -.04em;
    }
    .estimate-price {
        margin: .2rem 0;
        color: var(--brand);
        font-size: clamp(2.4rem, 4vw, 3.25rem);
        font-weight: 850;
        letter-spacing: -.065em;
    }
    .estimate-range { color: var(--muted); font-size: .92rem; }
    [data-testid="stVerticalBlockBorderWrapper"] {
        border-color: var(--line) !important;
        border-radius: 20px;
        background: var(--surface);
        box-shadow: 0 8px 24px rgba(45, 39, 96, .055);
    }
    [data-testid="stCustomComponentV1"] iframe {
        border: 1px solid #dcd7ff !important;
        border-radius: 22px !important;
        box-shadow: 0 12px 30px rgba(62, 52, 137, .13);
    }
    .listing-location {
        display: inline-flex;
        padding: .35rem .62rem;
        border-radius: 999px;
        color: #5142be;
        background: #f0edff;
        font-size: .7rem;
        font-weight: 750;
    }
    .listing-price {
        margin: .25rem 0;
        color: var(--ink);
        font-size: 1.7rem;
        font-weight: 820;
        letter-spacing: -.05em;
    }
    .listing-price span { color: var(--muted); font-size: .8rem; font-weight: 500; }
    .listing-meta { color: var(--muted); font-size: .85rem; line-height: 1.6; }
    .listing-art {
        display: flex;
        align-items: center;
        justify-content: space-between;
        min-height: 88px;
        margin: -.4rem -.35rem .8rem;
        padding: .8rem 1rem;
        overflow: hidden;
        border-radius: 15px;
        background:
            radial-gradient(circle at 80% 5%, rgba(255,255,255,.56), transparent 22%),
            linear-gradient(125deg, #dbd5ff 0%, #f7d8d0 54%, #f8edc8 100%);
    }
    .listing-art.private { background: linear-gradient(125deg, #cceee4, #d9e3ff 58%, #fbdfd0); }
    .listing-art.shared { background: linear-gradient(125deg, #ffdbcf, #ffe9b8 58%, #f3d9ff); }
    .listing-art.hotel { background: linear-gradient(125deg, #cbd9ff, #d9d4ff 58%, #f6d1de); }
    .listing-art-icon { font-size: 2.35rem; filter: drop-shadow(0 5px 5px rgba(41,33,96,.12)); }
    .listing-art-label { color: rgba(34,32,68,.65); font-size: .7rem; font-weight: 750; letter-spacing: .1em; text-transform: uppercase; }
    .listing-title { min-height: 3.3rem; margin: .7rem 0 .2rem; color: var(--ink); font-size: 1.02rem; font-weight: 760; line-height: 1.4; }
    .result-label {
        margin-bottom: .4rem;
        color: var(--muted);
        font-size: .8rem;
        font-weight: 650;
        letter-spacing: .07em;
        text-transform: uppercase;
    }
    .result-value {
        margin: 0 0 .35rem;
        color: var(--brand);
        font-size: 2rem;
        font-weight: 780;
        letter-spacing: -.04em;
    }
    .result-range { color: var(--ink); font-size: 1rem; font-weight: 600; }
    .result-note { margin-top: .65rem; color: var(--muted); font-size: .85rem; }
    div.stButton > button[kind="primary"] {
        min-height: 2.8rem;
        border: 0;
        border-radius: 12px;
        color: #fff;
        background: var(--brand);
        font-weight: 750;
        box-shadow: 0 7px 16px rgba(101,84,232,.2);
    }
    div.stButton > button[kind="primary"]:hover { background: var(--brand-dark); border: 0; transform: translateY(-1px); }
    .st-key-workflow-results [data-testid="stButton"] button,
    .st-key-workflow-form-actions [data-testid="stButton"] button {
        min-height: 2.65rem;
        border: 1px solid var(--brand);
        border-radius: 12px;
        color: #fff !important;
        background: var(--brand) !important;
        font-weight: 720;
        transition: background .18s ease, box-shadow .18s ease, transform .18s ease;
    }
    .st-key-workflow-results [data-testid="stButton"] button p,
    .st-key-workflow-form-actions [data-testid="stButton"] button p {
        color: #fff !important;
    }
    .st-key-workflow-results [data-testid="stHorizontalBlock"] {
        flex-direction: row !important;
        flex-wrap: nowrap !important;
        align-items: center;
    }
    .st-key-workflow-results [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
        flex: 0 0 auto !important;
        width: auto !important;
        min-width: max-content !important;
    }
    .st-key-workflow-results [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:last-child {
        flex: 1 1 0% !important;
        min-width: 0 !important;
    }
    .st-key-workflow-results [data-testid="stButton"] button:hover,
    .st-key-workflow-form-actions [data-testid="stButton"] button:hover {
        border-color: var(--brand-dark);
        color: #fff !important;
        background: var(--brand-dark) !important;
        box-shadow: 0 6px 16px rgba(74,59,197,.2);
        transform: translateY(-1px);
    }
    @keyframes workflow-step-enter {
        0% { opacity: 0; transform: translateY(36px) scale(.96); filter: blur(5px); }
        68% { opacity: 1; transform: translateY(-3px) scale(1.008); filter: blur(0); }
        84% { transform: translateY(1px) scale(.998); }
        100% { opacity: 1; transform: translateY(0) scale(1); filter: blur(0); }
    }
    @keyframes zone-selection-confirm {
        0% { opacity: 0; transform: translateY(9px) scale(.72); box-shadow: 0 0 0 0 rgba(101,84,232,.36); }
        48% { opacity: 1; transform: translateY(-2px) scale(1.12); box-shadow: 0 0 0 8px rgba(101,84,232,.14); }
        76% { transform: translateY(1px) scale(.97); box-shadow: 0 0 0 3px rgba(101,84,232,.08); }
        100% { opacity: 1; transform: translateY(0) scale(1); box-shadow: 0 5px 14px rgba(101,84,232,.2); }
    }
    .st-key-workflow-map,
    .st-key-workflow-form,
    .st-key-workflow-results,
    .st-key-workflow-results-content,
    .estimate-panel,
    .probability-list,
    .listing-art {
        animation: workflow-step-enter .72s cubic-bezier(.16,1,.3,1) both;
    }
    [data-testid="stLinkButton"] a {
        border: 1px solid #dcd7ff;
        border-radius: 11px;
        color: var(--brand) !important;
        background: #f5f3ff;
        font-weight: 700;
    }
    [data-testid="stLinkButton"] a:hover { border-color: var(--brand); background: #eeebff; }
    [data-testid="stTabs"] [role="tablist"] { gap: .45rem; border-bottom: 1px solid var(--line); }
    [data-testid="stTabs"] button { font-weight: 700; }
    [data-testid="stTabs"] button[aria-selected="true"] { color: var(--brand); }
    [data-testid="stSlider"] [role="slider"] {
        z-index: 1;
        width: 28px;
        height: 28px;
        margin: 0 0 0 -8px;
        box-sizing: border-box;
        border: 2px solid #fff;
        background: var(--brand);
        box-shadow: 0 3px 9px rgba(48,39,117,.28);
        transition: box-shadow .18s ease, transform .18s ease;
    }
    [data-testid="stSlider"] [role="slider"]:focus-visible {
        box-shadow: 0 0 0 4px rgba(101,84,232,.2), 0 3px 9px rgba(48,39,117,.28);
    }
    [data-testid="stSlider"] [role="slider"]::after {
        display: block;
        width: 15px;
        height: 15px;
        background-position: center;
        background-repeat: no-repeat;
        background-size: contain;
        content: "";
        pointer-events: none;
    }
    .st-key-_capacidad [role="slider"]::after {
        background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23fff' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='12' cy='7' r='4'/%3E%3Cpath d='M5 21v-2a7 7 0 0 1 14 0v2'/%3E%3C/svg%3E");
    }
    .st-key-_habitaciones [role="slider"]::after {
        background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23fff' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M3 19V5M3 14h18v5M7 14V9h6a4 4 0 0 1 4 4v1M3 19v2M21 19v2'/%3E%3C/svg%3E");
    }
    .st-key-_banos [role="slider"]::after {
        background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23fff' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M4 12h16l-1.3 6.1A3 3 0 0 1 15.8 20H8.2a3 3 0 0 1-2.9-1.9L4 12Z'/%3E%3Cpath d='M6 12V6a3 3 0 0 1 5.8-1M8 20v2M16 20v2M4 12h16'/%3E%3C/svg%3E");
    }
    [data-testid="stSelectbox"] [data-baseweb="select"] > div {
        border-color: #dedaf2;
        border-radius: 12px;
    }
    [data-testid="stSelectbox"] [data-baseweb="select"] > div:focus-within {
        border-color: var(--brand);
        box-shadow: 0 0 0 2px rgba(101,84,232,.12);
    }
    .probability-list { display: grid; gap: .9rem; margin-top: .6rem; }
    .probability-head { display:flex; justify-content:space-between; margin-bottom:.35rem; color:var(--ink); font-size:.84rem; font-weight:700; }
    .probability-track { height: 10px; overflow:hidden; border-radius:99px; background:#eceaf5; }
    .probability-fill { height:100%; border-radius:99px; }
    .map-legend {
        display:flex; align-items:center; gap:.5rem; width:max-content;
        margin-top:.5rem; padding:.4rem .65rem; border:1px solid #e6e2fb;
        border-radius:999px; color:#5f5a78; background:rgba(255,255,255,.92);
        font-size:.73rem; font-weight:650;
    }
    .map-legend-swatch {
        width: 14px; height: 14px; border: 2px solid #4a3bc5; border-radius: 4px;
        background: rgba(101,84,232,.55); box-shadow: 0 0 0 2px rgba(201,243,107,.55);
    }
    [data-testid="stMetricValue"] { color: var(--brand); }
    [data-testid="stMetric"] {
        padding: 1rem 1.1rem;
        border: 1px solid var(--line);
        border-radius: 18px;
        background: var(--surface);
        box-shadow: 0 6px 18px rgba(45,39,96,.045);
    }
    [data-testid="stDataFrame"] { border: 1px solid var(--line); border-radius: 15px; overflow: hidden; }
    [data-testid="stAlert"] { border-radius: 14px; }
    @media (max-width: 700px) {
        .block-container { padding: 1rem 1rem 2rem; }
        .hero { padding: 1.6rem; border-radius: 20px; }
        .brand-tag { font-size: .68rem; }
        .listing-title { min-height: 0; }
        .estimate-copy { max-width: 78%; }
        .estimate-art { right: -.15rem; width: 38%; max-height: 82%; opacity: .48; }
    }
    @media (prefers-reduced-motion: reduce) {
        .st-key-workflow-map,
        .st-key-workflow-form,
        .st-key-workflow-results,
        .st-key-workflow-results-content,
        .estimate-panel,
        .probability-list,
        .listing-art {
            animation: none;
        }
        .selected-zone { animation: none; }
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
    <div class="brand-name">CASA<span style="color:#6554e8">.</span>ESTUDIO</div>
    <div class="brand-tag">Tu mercado, más claro</div>
</div>
<section class="hero">
    <div class="hero-kicker">✦ Inteligencia de mercado · Ciudad de México</div>
    <h1>El precio correcto cambia todo.</h1>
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
            zoom_start=11,
            min_zoom=10,
            max_zoom=13,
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
                "World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}"
            ),
            attr="Tiles &copy; Esri, HERE, Garmin, OpenStreetMap contributors",
            name="Mapa urbano",
            overlay=False,
            control=False,
        ).add_to(mapa)
        for feature in limites_alcaldias["features"]:
            nombre_alcaldia = feature["properties"]["NOMGEO"]
            coordenadas = feature["geometry"]["coordinates"]
            anillos = [
                [(latitud, longitud) for longitud, latitud in anillo]
                for anillo in coordenadas
            ]
            folium.Polygon(
                locations=anillos,
                color="#9189b4",
                weight=1.25,
                opacity=1,
                fill=True,
                fill_color="#a7a0d4",
                fill_opacity=.12,
                tooltip=folium.Tooltip(
                    nombre_alcaldia,
                    sticky=True,
                    style=(
                        "font-family: sans-serif; font-size: 13px; "
                        "font-weight: 700; color: #222044;"
                    ),
                ),
                smooth_factor=2.0,
            ).add_to(mapa)

        with st.container(key="workflow-map"):
            st_folium(
                mapa,
                height=510,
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
            st.markdown('<div class="section-heading">2 · Cuéntanos sobre tu espacio</div>',
                        unsafe_allow_html=True)
            st.markdown(
                '<div class="map-hint">Zona seleccionada: '
                f'<span class="selected-zone">{html.escape(alcaldia)}</span>'
                ' · La estimación toma unos segundos.</div>',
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
            alcaldia = st.selectbox(
                "Alcaldía",
                alcaldias,
                help="También puedes cambiar la zona tocando su área en el mapa.",
                key="_alcaldia_widget",
            )
            st.session_state["_alcaldia_seleccionada"] = alcaldia
            tipo = st.selectbox(
                "Tipo de alojamiento",
                list(TIPOS),
                format_func=TIPOS.get,
                key="_tipo_alojamiento",
            )
            capacidad = st.slider("Huéspedes", min_value=1, max_value=16, step=1, key="_capacidad")
            habitaciones = st.slider("Habitaciones", min_value=0, max_value=10, step=1, key="_habitaciones")
            banos = st.slider("Baños", min_value=0.5, max_value=8.0, step=0.5, key="_banos")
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
            colores_categoria = {"Bajo": "#6554e8", "Medio": "#ff8e72", "Alto": "#84b927"}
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
    st.markdown('<div class="section-heading">Rendimiento en datos no utilizados para entrenar</div>', unsafe_allow_html=True)
    m1, m2, m3 = st.columns(3)
    m1.metric("Exactitud del KNN", f"{k['exactitud']:.1%}")
    m2.metric("F1 macro", f"{k['f1_macro']:.1%}")
    m3.metric("Anuncios de prueba", f"{res['n_test']:,}")
    st.caption(f"Entrenamiento: {res['n_train']:,} anuncios · Parámetros seleccionados por validación cruzada: "
               f"`{res['mejores_parametros']}` · Variables: `{res['conjunto_variables']}`.")
    st.markdown('<div class="section-heading">Comparación con modelos de referencia</div>', unsafe_allow_html=True)
    comp = pd.DataFrame({"Exactitud": [k["exactitud"], b["exactitud"], a["exactitud"]],
                         "F1 macro": [k["f1_macro"], b["f1_macro"], a["f1_macro"]]},
                        index=["KNN", "Referencia (b): moda por alcaldía y tipo",
                               "Referencia (a): clase más frecuente"])
    st.dataframe(comp, use_container_width=True)
    mc = res["matriz_confusion"]
    st.markdown('<div class="section-heading">Matriz de confusión <span style="color:#64748b;font-size:.85rem;font-weight:500">· filas: categoría real, columnas: predicha</span></div>', unsafe_allow_html=True)
    st.dataframe(pd.DataFrame(mc["valores"], index=mc["etiquetas"], columns=mc["etiquetas"]),
                 use_container_width=True)
    st.markdown('<div class="section-heading">Exactitud por alcaldía</div>', unsafe_allow_html=True)
    st.dataframe(pd.DataFrame(res["exactitud_por_alcaldia"]).T.rename(columns={"n": "anuncios"}))
