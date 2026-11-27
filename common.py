"""Funciones compartidas por train.py y app.py (RF01, RF02)."""
import json
import re

import numpy as np
import pandas as pd

CLASES = ["Bajo", "Medio", "Alto"]

# Servicios que se convierten en variables binarias (palabra clave en minúsculas)
SERVICIOS = {
    "wifi": "wifi",
    "cocina": "kitchen",
    "aire_acondicionado": "air conditioning",
    "estacionamiento": "parking",
    "lavadora": "washer",
    "espacio_trabajo": "dedicated workspace",
    "tv": "tv",
    "alberca": "pool",
    "gimnasio": "gym",
    "elevador": "elevator",
}
COLS_NUM = ["accommodates", "bedrooms", "bathrooms"] + list(SERVICIOS)
COLS_CAT = ["neighbourhood_cleansed", "room_type"]
COLS_GEO = ["latitude", "longitude"]


def _precio_a_numero(serie):
    return pd.to_numeric(serie.astype(str).str.replace(r"[$,]", "", regex=True), errors="coerce")


def _banos(texto):
    """'1.5 baths' -> 1.5 ; 'Half-bath' -> 0.5 ; vacío -> NaN."""
    if not isinstance(texto, str):
        return np.nan
    m = re.search(r"(\d+(?:\.\d+)?)", texto)
    if m:
        return float(m.group(1))
    return 0.5 if "half" in texto.lower() else np.nan


def _servicios(texto):
    try:
        lista = [a.lower() for a in json.loads(texto)]
    except (TypeError, ValueError):
        lista = []
    return {n: int(any(k in a for a in lista)) for n, k in SERVICIOS.items()}


def cargar_y_depurar(ruta_csv):
    """RF01: carga el CSV, convierte el precio y construye las variables."""
    df = pd.read_csv(ruta_csv, low_memory=False)
    df["price_mxn"] = _precio_a_numero(df["price"])
    df = df[df["price_mxn"] > 0].copy()
    df["bathrooms"] = df["bathrooms_text"].map(_banos)
    serv = pd.DataFrame([_servicios(a) for a in df["amenities"]], index=df.index)
    df = pd.concat([df, serv], axis=1)
    cols = ["id", "name", "listing_url", "price_mxn", "latitude", "longitude"] + COLS_CAT + [
        "accommodates", "bedrooms", "bathrooms"] + list(SERVICIOS)
    return df[cols].reset_index(drop=True)


def asignar_categoria(precio, cortes):
    """Terciles: Bajo <= c1 < Medio <= c2 < Alto."""
    return np.where(precio <= cortes[0], "Bajo", np.where(precio <= cortes[1], "Medio", "Alto"))
