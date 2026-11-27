# CASA.ESTUDIO · Estimador de precios de renta en CDMX

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Interfaz-Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![scikit--learn](https://img.shields.io/badge/ML-scikit--learn%201.6.1-F7931E?logo=scikitlearn&logoColor=white)
![Pandas](https://img.shields.io/badge/Datos-Pandas-150458?logo=pandas&logoColor=white)
![Folium](https://img.shields.io/badge/Mapa-Folium-77B829)
![Estado](https://img.shields.io/badge/Estado-Prototipo%20funcional-6554E8)

Aplicación web interactiva para explorar precios de renta por noche en la Ciudad de México. El usuario elige una alcaldía, describe su alojamiento y recibe una categoría de precio, un rango orientativo calculado a partir de anuncios comparables y una lista de alojamientos similares.

> **Importante:** la estimación es orientativa. Se basa en los datos disponibles y no representa una tarifa garantizada, una tasación profesional ni necesariamente un precio actualizado en tiempo real.

## Contenido

- [Características](#características)
- [Vista general](#vista-general)
- [Tecnologías](#tecnologías)
- [Cómo funciona la estimación](#cómo-funciona-la-estimación)
- [Datos y variables](#datos-y-variables)
- [Entrenamiento y evaluación](#entrenamiento-y-evaluación)
- [Instalación](#instalación)
- [Ejecución](#ejecución)
- [Estructura del proyecto](#estructura-del-proyecto)
- [Limitaciones](#limitaciones)
- [Solución de problemas](#solución-de-problemas)

## Características

- Selección de una de las 16 alcaldías de la CDMX desde un mapa interactivo.
- Flujo guiado: **selección de zona → formulario → resultados**.
- Formulario para indicar tipo de alojamiento, huéspedes, habitaciones, baños y servicios.
- Clasificación orientativa de precio en tres categorías: **Bajo**, **Medio** y **Alto**.
- Mediana y rango intercuartílico de precios de anuncios similares.
- Visualización de probabilidades por categoría.
- Tarjetas con hasta seis anuncios de referencia y enlaces a los anuncios originales.
- Mapa de las ubicaciones de anuncios similares.
- Panel con métricas del modelo, comparación contra referencias y matriz de confusión.
- Interfaz desarrollada en Streamlit, con mapa y límites de alcaldías en GeoJSON.

## Vista general

La aplicación tiene dos secciones principales:

1. **Estimar precio:** guía al usuario desde la selección de alcaldía hasta la estimación y comparación de anuncios.
2. **Cómo funciona:** muestra métricas de evaluación del clasificador y resultados desglosados por alcaldía.

```mermaid
flowchart LR
    U[Usuario] --> M[Selecciona alcaldía en el mapa]
    M --> F[Completa el formulario]
    F --> X[Se construye el perfil del alojamiento]
    X --> K[Pipeline KNN]
    K --> C[Categoría y probabilidades]
    K --> N[Anuncios vecinos]
    N --> R[Mediana y rango de precios]
    N --> T[Tarjetas y mapa de anuncios similares]
    C --> V[Resultados en Streamlit]
    R --> V
    T --> V
```

## Tecnologías

| Tecnología | Uso en el proyecto |
|---|---|
| **Python** | Lenguaje de la aplicación y del proceso de entrenamiento. |
| **Streamlit** | Interfaz web, formulario, estado de sesión, gráficos y tablas. |
| **scikit-learn** | Preprocesamiento, búsqueda de hiperparámetros, clasificador KNN y métricas. |
| **Pandas** | Lectura, limpieza, transformación y consulta de los datos. |
| **NumPy** | Transformaciones numéricas y asignación de categorías. |
| **Joblib** | Guardado y carga del modelo entrenado y sus datos de referencia. |
| **Folium** | Construcción del mapa interactivo de alcaldías. |
| **streamlit-folium** | Integración del mapa de Folium con Streamlit. |
| **GeoJSON** | Geometrías utilizadas para dibujar los límites de las alcaldías. |

El mapa utiliza una capa base de Esri servida por internet. Se necesita conexión para cargar las imágenes cartográficas; las geometrías de alcaldías se leen desde el archivo local `alcaldias_cdmx.geojson`.

## Cómo funciona la estimación

El sistema utiliza un clasificador **K-Nearest Neighbors (KNN)**, o K vecinos más cercanos. En lugar de producir una regresión directa de precio, combina dos resultados:

1. **Clasificación:** asigna el perfil del alojamiento a una categoría de precio.
2. **Consulta de vecinos:** busca anuncios de referencia con características similares y resume sus precios.

### Flujo del modelo

```mermaid
flowchart TD
    A[Datos del formulario] --> B[Crear una fila con las variables]
    B --> C[Agregar coordenadas promedio de la alcaldía]
    C --> D[Preprocesamiento del pipeline]
    D --> E[Variables numéricas: imputación y escalado]
    D --> F[Variables categóricas: One-Hot Encoding]
    E --> G[KNN]
    F --> G
    G --> H[Categoría predicha y predict_proba]
    G --> I[51 vecinos más cercanos]
    I --> J[Mediana de sus precios]
    I --> L[Percentiles 25 y 75]
    H --> K[Resultado orientativo]
    J --> K
    L --> K
```

### Variables del perfil

El perfil usado por el modelo incluye:

- **Zona:** alcaldía.
- **Tipo de alojamiento:** espacio completo, cuarto privado, cuarto compartido o habitación de hotel.
- **Capacidad:** huéspedes que puede alojar.
- **Habitaciones y baños.**
- **Servicios:** WiFi, cocina, aire acondicionado, estacionamiento, lavadora, espacio de trabajo, TV, alberca, gimnasio y elevador.
- **Ubicación:** latitud y longitud.

Como el formulario solicita la alcaldía y no una dirección exacta, la aplicación asigna al perfil las coordenadas promedio de los anuncios de referencia de esa alcaldía.

### Categorías y precio orientativo

Los límites actuales de categoría se calcularon con los precios del conjunto de entrenamiento:

| Categoría | Regla actual |
|---|---:|
| **Bajo** | Hasta **$1,113.47 MXN** |
| **Medio** | Más de **$1,113.47** y hasta **$1,950.00 MXN** |
| **Alto** | Más de **$1,950.00 MXN** |

Estos límites corresponden a terciles de los precios de entrenamiento, después de excluir los valores por encima del percentil 99. Se mantienen en el artefacto del modelo y pueden cambiar al volver a entrenarlo con datos distintos.

La cifra principal del resultado se calcula como la **mediana** de los precios de los 51 vecinos encontrados. El intervalo mostrado usa los percentiles 25 y 75 de esos precios; describe la distribución observada entre los comparables, no un intervalo de confianza estadístico.

La probabilidad de cada categoría se obtiene mediante `predict_proba` del KNN. Es la distribución de votos ponderados de los vecinos según la configuración entrenada, no una garantía de que el precio real pertenezca a esa categoría.

## Datos y variables

El archivo de entrenamiento esperado es `listings.csv`. Debe incluir las columnas necesarias para preparar las variables, entre ellas:

- `price`
- `neighbourhood_cleansed`
- `room_type`
- `latitude`
- `longitude`
- `accommodates`
- `bedrooms`
- `bathrooms_text`
- `amenities`

El preprocesamiento compartido en `common.py`:

- Convierte el precio a número y conserva registros con precio positivo.
- Extrae el número de baños de `bathrooms_text`; reconoce los medios baños.
- Interpreta `amenities` como una lista JSON y busca las diez categorías de servicios utilizadas.
- Conserva las variables necesarias para el entrenamiento y la aplicación.

El archivo `listings.csv` está excluido de Git mediante `.gitignore`, debido a su tamaño y porque es un conjunto de datos local. Se necesita una copia compatible solo para volver a entrenar el modelo. **La aplicación puede ejecutarse sin el CSV** si ya están presentes los artefactos entrenados indicados en [Estructura del proyecto](#estructura-del-proyecto).

> Utiliza únicamente datos que tengas derecho a procesar y compartir. Revisa las condiciones de uso y la licencia del conjunto de datos que proporciones.

## Entrenamiento y evaluación

El script `train.py` realiza estos pasos:

1. Carga y limpia el CSV mediante las funciones de `common.py`.
2. Divide los datos en entrenamiento y prueba con `test_size=0.20` y semilla `42`, antes de ajustar transformaciones.
3. Calcula en entrenamiento el percentil 99 de precio y elimina del entrenamiento y prueba los registros por encima de ese límite.
4. Calcula en entrenamiento los límites de las tres categorías.
5. Construye un pipeline con:
   - Imputación por mediana y `StandardScaler` para las variables numéricas.
   - `OneHotEncoder(handle_unknown="ignore")` para alcaldía y tipo de alojamiento.
   - `KNeighborsClassifier` para clasificar en Bajo, Medio o Alto.
6. Compara dos variantes: con coordenadas y sin coordenadas.
7. Busca hiperparámetros mediante validación cruzada estratificada de cinco particiones, optimizando **F1 macro**.
8. Evalúa la variante seleccionada una vez sobre el conjunto de prueba.
9. Guarda el modelo, los datos de referencia y el resumen de métricas para la aplicación.

La búsqueda considera:

- Vecinos: `5`, `9`, `15`, `25`, `35` y `51`.
- Métrica: distancia euclidiana o Manhattan.
- Pesos: uniformes o inversamente ponderados por distancia.

### Rendimiento registrado

Las cifras siguientes corresponden a los artefactos que están actualmente en el proyecto; pueden cambiar al volver a entrenar:

| Indicador | Resultado |
|---|---:|
| Registros con precio válido antes del filtrado de valores atípicos | 28,360 |
| Registros usados para entrenamiento | 22,461 |
| Registros usados para prueba | 5,615 |
| F1 macro de validación cruzada | 0.7031 |
| Exactitud del KNN en prueba | 71.04% |
| F1 macro del KNN en prueba | 0.7112 |

Hiperparámetros seleccionados en el artefacto actual:

```text
n_neighbors = 51
metric = manhattan
weights = distance
```

En el mismo conjunto de prueba, las referencias registradas son:

| Referencia | Exactitud | F1 macro |
|---|---:|---:|
| KNN seleccionado | 71.04% | 0.7112 |
| Categoría más frecuente global | 34.11% | 0.1695 |
| Moda por alcaldía y tipo de alojamiento | 55.62% | 0.5280 |

La aplicación permite consultar también la matriz de confusión, el reporte de clasificación y la exactitud por alcaldía.

## Instalación

Se recomienda Python 3.9 o posterior. El entorno de desarrollo actual utiliza Python 3.9 y `requirements.txt` fija scikit-learn en la versión 1.6.1.

### macOS o Linux

Desde la carpeta del proyecto:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Windows PowerShell

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Ejecución

### Iniciar la aplicación

```bash
streamlit run app.py
```

Streamlit mostrará en la terminal la dirección local para abrir en el navegador, normalmente:

```text
http://localhost:8501
```

La aplicación necesita estos archivos en la carpeta del proyecto:

- `modelo_knn.joblib`
- `resultados.json`
- `alcaldias_cdmx.geojson`
- `estimate-illustration.svg`

### Volver a entrenar el modelo

Coloca un `listings.csv` compatible en la raíz y ejecuta:

```bash
python train.py
```

También puedes indicar una ruta diferente:

```bash
python train.py ruta/al/archivo.csv
```

El entrenamiento genera o reemplaza:

- `modelo_knn.joblib`: pipeline seleccionado, variables, límites de categoría, corte de valores atípicos y anuncios de referencia.
- `resultados.json`: tamaños de conjuntos, hiperparámetros, métricas, matriz de confusión y resultados por alcaldía.

Al finalizar, vuelve a iniciar o recarga la aplicación para utilizar los nuevos artefactos.

> El modelo se serializa con Joblib. Carga únicamente artefactos que hayas generado tú o cuya procedencia sea de confianza.

## Estructura del proyecto

```text
.
├── app.py                       # Interfaz Streamlit y lógica de estimación
├── common.py                    # Limpieza de datos y variables compartidas
├── train.py                     # Entrenamiento, búsqueda y evaluación del modelo
├── requirements.txt             # Dependencias de Python
├── .gitignore                   # Excluye entorno, cachés, secretos y dataset local
├── .streamlit/
│   └── config.toml              # Color primario de la interfaz
├── alcaldias_cdmx.geojson       # Geometrías del mapa de alcaldías
├── estimate-illustration.svg    # Ilustración de la sección de resultados
├── modelo_knn.joblib            # Pipeline y referencias entrenadas
├── resultados.json              # Métricas guardadas durante el entrenamiento
└── listings.csv                 # Dataset local, no incluido en Git
```

El flujo de datos y artefactos es:

```mermaid
flowchart LR
    CSV[listings.csv] --> C[common.py: limpieza y variables]
    C --> T[train.py: división y búsqueda de hiperparámetros]
    T --> P[Pipeline seleccionado]
    T --> M[modelo_knn.joblib]
    T --> R[resultados.json]
    P --> M
    M --> A[app.py]
    R --> A
    G[alcaldias_cdmx.geojson] --> A
    S[estimate-illustration.svg] --> A
    A --> W[Aplicación web Streamlit]
```

## Limitaciones

- El resultado depende de la cobertura, calidad y fecha de los datos disponibles.
- El modelo clasifica precios en categorías amplias; no predice de forma directa un precio exacto mediante regresión.
- La cifra monetaria se resume usando los anuncios vecinos disponibles y puede variar si cambian los datos o el entrenamiento.
- La ubicación se representa mediante coordenadas promedio de una alcaldía, no mediante la dirección exacta del alojamiento.
- La cantidad de anuncios puede variar mucho entre alcaldías. La aplicación advierte cuando hay menos de 50 referencias para una zona.
- Las características observadas en los anuncios no necesariamente reflejan disponibilidad, calidad, ocupación, estacionalidad, impuestos, comisiones o condiciones actuales.
- Los anuncios similares son vecinos en el espacio de variables transformadas por el pipeline; no constituyen una validación de que sean idénticos al alojamiento consultado.
- Las métricas de prueba describen el conjunto evaluado y no garantizan el mismo rendimiento sobre datos futuros.

## Solución de problemas

### Falta el modelo entrenado

Comprueba que `modelo_knn.joblib` y `resultados.json` estén en la raíz del proyecto. Si necesitas generarlos, instala las dependencias, coloca el CSV compatible y ejecuta:

```bash
python train.py
```

### No encuentro `listings.csv`

El dataset se excluye deliberadamente del repositorio mediante `.gitignore`. Para entrenar necesitas obtener y colocar localmente una copia autorizada con las columnas esperadas. Si los artefactos entrenados ya están presentes, puedes iniciar la app sin ese archivo.

### Error al cargar `modelo_knn.joblib`

Los archivos de Joblib dependen de las versiones de las bibliotecas con las que fueron creados. Instala las dependencias del proyecto desde `requirements.txt`. Si persiste el error y cuentas con el dataset compatible, vuelve a generar los artefactos:

```bash
python train.py
```

### El mapa aparece sin calles o no carga

La capa base del mapa se sirve desde Esri y requiere conexión a internet. Comprueba la conexión y que la red permita acceder a los servicios cartográficos externos.

## Licencia y uso de datos

Antes de publicar o redistribuir este proyecto, agrega la licencia que corresponda al código y confirma los permisos de uso del dataset, de las geometrías y de los servicios cartográficos. No se asigna una licencia automáticamente por incluir estos archivos.
