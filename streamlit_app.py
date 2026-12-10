
import streamlit as st
import pandas as pd
import plotly.express as px
import requests
import unicodedata

# ============================================================
# 1. CONFIGURACIÓN
# ============================================================

st.set_page_config(
    page_title="EOAP - Mapa provincial",
    page_icon="🗺️",
    layout="wide"
)

st.title("Apartamentos turísticos en España")
st.caption("EOAP · Distribución provincial · Total anual")

# ============================================================
# 2. CARGAR DATOS
# ============================================================

@st.cache_data
def cargar_datos():
    df = pd.read_csv(
        "./datos/EOAP_67183_clean.csv",
        sep=";",
        dtype=str,
        encoding="utf-8"
    )

    # Seleccionar únicamente el total de cada provincia
    df = df[df["Origen"] == "Total"].copy()

    # Convertir Total a numérico
    df["Total"] = pd.to_numeric(
        df["Total"],
        errors="coerce"
    )

    return df


df = cargar_datos()

st.write(f"**Provincias cargadas:** {len(df)}")




# ============================================================
# 3. CARGAR GEOJSON DE PROVINCIAS
# ============================================================

@st.cache_data
def cargar_geojson():

    url = (
        "https://raw.githubusercontent.com/"
        "codeforgermany/click_that_hood/main/"
        "public/data/spain-provinces.geojson"
    )

    respuesta = requests.get(url, timeout=30)
    respuesta.raise_for_status()

    return respuesta.json()


geojson = cargar_geojson()


# ============================================================
# 4. NORMALIZAR NOMBRES
# ============================================================

def normalizar(texto):
    texto = str(texto).strip().lower()
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(
        c for c in texto
        if unicodedata.category(c) != "Mn"
    )
    return texto


# Equivalencias entre los nombres del GeoJSON y el CSV
equivalencias = {
    "a coruna": "coruna, a",
    "alacant/alicante": "alicante/alacant",
    "bizkaia/vizcaya": "bizkaia",
    "castello/castellon": "castellon/castello",
    "gipuzkoa/guipuzcoa": "gipuzkoa",
    "illes balears": "balears, illes",
    "la rioja": "rioja, la",
    "las palmas": "palmas, las",
    "valencia/valencia": "valencia/valencia",
}


df["Provincia_norm"] = df["Provincia"].apply(normalizar)

df["Provincia_norm"] = df["Provincia_norm"].replace(
    equivalencias
)

for feature in geojson["features"]:
    nombre = feature["properties"]["name"]
    nombre_norm = normalizar(nombre)

    feature["properties"]["provincia_norm"] = (
        equivalencias.get(nombre_norm, nombre_norm)
    )

# ============================================================
# 5. COMPROBAR COINCIDENCIAS
# ============================================================

provincias_csv = set(df["Provincia_norm"])

provincias_mapa = {
    f["properties"]["provincia_norm"]
    for f in geojson["features"]
}

coincidentes = provincias_csv.intersection(provincias_mapa)
sin_mapa = provincias_csv - provincias_mapa

if sin_mapa:
    st.warning(
        f"Provincias sin correspondencia geográfica: {sin_mapa}"
    )

st.write(f"**Provincias representadas:** {len(coincidentes)}")

# ============================================================
# 6. MAPA COROPLÉTICO
# ============================================================

fig = px.choropleth(
    df,
    geojson=geojson,
    locations="Provincia_norm",
    featureidkey="properties.provincia_norm",
    color="Total",
    hover_name="Provincia",
    hover_data={
        "Total": ":,.0f",
        "Provincia_norm": False
    },
    color_continuous_scale="YlOrRd",
    labels={
        "Total": "Total anual"
    },
    title="Total anual por provincia"
)

fig.update_geos(
    fitbounds="locations",
    visible=False
)

fig.update_layout(
    height=700,
    margin=dict(l=0, r=0, t=50, b=0)
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# ============================================================
# 7. TABLA DE DATOS
# ============================================================

with st.expander("Consultar datos provinciales"):

    st.dataframe(
        df[["Provincia", "Total"]].sort_values(
            "Total",
            ascending=False
        ),
        use_container_width=True,
        hide_index=True
    )
