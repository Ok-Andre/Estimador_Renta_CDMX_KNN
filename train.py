"""Entrena y evalúa el clasificador KNN (RF02, RF03, RF07).

Uso:  python train.py [ruta/listings.csv]
"""
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from common import CLASES, COLS_CAT, COLS_GEO, COLS_NUM, asignar_categoria, cargar_y_depurar

SEMILLA = 42
BASE = Path(__file__).parent
ruta = sys.argv[1] if len(sys.argv) > 1 else BASE / "listings.csv"

df = cargar_y_depurar(ruta)
print(f"Anuncios con precio válido: {len(df)}")

# 1) Partición ANTES de cualquier transformación (prevención de fuga de información)
train, test = train_test_split(df, test_size=0.20, random_state=SEMILLA)

# 2) Todo lo que depende de los datos se calcula SOLO con entrenamiento
tope = float(train["price_mxn"].quantile(0.99))            # filtro de atípicos
train = train[train["price_mxn"] <= tope].copy()
test = test[test["price_mxn"] <= tope].copy()
cortes = [float(train["price_mxn"].quantile(1 / 3)), float(train["price_mxn"].quantile(2 / 3))]
train["categoria"] = asignar_categoria(train["price_mxn"], cortes)
test["categoria"] = asignar_categoria(test["price_mxn"], cortes)
print(f"Tope de precio (p99 train): {tope:,.0f} MXN | cortes: {cortes[0]:,.0f} y {cortes[1]:,.0f} MXN")
print(f"Train: {len(train)} | Test: {len(test)}")
print("Distribución en train:", train["categoria"].value_counts(normalize=True).round(3).to_dict())


def construir_pipeline(con_coordenadas):
    num = COLS_NUM + (COLS_GEO if con_coordenadas else [])
    pre = ColumnTransformer([
        ("num", Pipeline([("imp", SimpleImputer(strategy="median")), ("esc", StandardScaler())]), num),
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), COLS_CAT),
    ])
    return Pipeline([("pre", pre), ("knn", KNeighborsClassifier())]), num + COLS_CAT


rejilla = {
    "knn__n_neighbors": [5, 9, 15, 25, 35, 51],
    "knn__metric": ["euclidean", "manhattan"],
    "knn__weights": ["uniform", "distance"],
}
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEMILLA)

mejores = {}
for nombre, coords in [("sin_coordenadas", False), ("con_coordenadas", True)]:
    pipe, cols = construir_pipeline(coords)
    gs = GridSearchCV(pipe, rejilla, scoring="f1_macro", cv=cv, n_jobs=-1)
    gs.fit(train[cols], train["categoria"])
    mejores[nombre] = (gs, cols)
    print(f"[{nombre}] F1 macro CV = {gs.best_score_:.4f} | {gs.best_params_}")

elegido = max(mejores, key=lambda n: mejores[n][0].best_score_)
gs, cols = mejores[elegido]
modelo = gs.best_estimator_
print("Conjunto de variables elegido:", elegido)

# 3) Evaluación única sobre el conjunto de prueba
y_test = test["categoria"]
pred = modelo.predict(test[cols])


def metricas(y, p):
    return {"exactitud": round(accuracy_score(y, p), 4),
            "f1_macro": round(f1_score(y, p, average="macro"), 4)}


# Solución de referencia (a): clase más frecuente
dummy = DummyClassifier(strategy="most_frequent").fit(train[cols], train["categoria"])
# Solución de referencia (b): clase más frecuente por alcaldía y tipo
moda_global = train["categoria"].mode()[0]
tabla = train.groupby(COLS_CAT)["categoria"].agg(lambda s: s.mode()[0])
pred_regla = [tabla.get((a, t), moda_global) for a, t in zip(test[COLS_CAT[0]], test[COLS_CAT[1]])]

resultados = {
    "n_total": int(len(df)), "n_train": int(len(train)), "n_test": int(len(test)),
    "tope_precio_mxn": round(tope, 2), "cortes_mxn": [round(c, 2) for c in cortes],
    "conjunto_variables": elegido, "mejores_parametros": gs.best_params_,
    "f1_macro_cv": round(gs.best_score_, 4),
    "knn": metricas(y_test, pred),
    "referencia_a_clase_mas_frecuente": metricas(y_test, dummy.predict(test[cols])),
    "referencia_b_moda_por_alcaldia_y_tipo": metricas(y_test, pred_regla),
    "matriz_confusion": {"etiquetas": CLASES,
                         "valores": confusion_matrix(y_test, pred, labels=CLASES).tolist()},
    "reporte": classification_report(y_test, pred, labels=CLASES, output_dict=True, zero_division=0),
    "exactitud_por_alcaldia": (
        test.assign(ok=(pred == y_test.values)).groupby("neighbourhood_cleansed")["ok"]
        .agg(["mean", "size"]).round(3).rename(columns={"mean": "exactitud", "size": "n"})
        .sort_values("n", ascending=False).to_dict("index")),
}
print(json.dumps({k: resultados[k] for k in ["knn", "referencia_a_clase_mas_frecuente",
                                            "referencia_b_moda_por_alcaldia_y_tipo"]}, indent=2))
print(classification_report(y_test, pred, labels=CLASES, zero_division=0))
print("Matriz de confusión (filas=real, columnas=pred):", CLASES)
print(confusion_matrix(y_test, pred, labels=CLASES))

# 4) Artefactos para la aplicación
joblib.dump({"modelo": modelo, "columnas": cols, "cortes": cortes, "tope": tope,
             "referencia": train.drop(columns=["categoria"]).reset_index(drop=True)},
            BASE / "modelo_knn.joblib", compress=3)
with open(BASE / "resultados.json", "w", encoding="utf-8") as f:
    json.dump(resultados, f, ensure_ascii=False, indent=2)
print(f"Artefactos guardados en {BASE}/")
