import streamlit as st
import pandas as pd
import numpy as np


# --------------------------------------------------
# 1. CONFIGURACIÓN
# --------------------------------------------------

st.set_page_config(
    page_title="Dashboard de ventas",
    page_icon="📊",
    layout="wide"
)


# --------------------------------------------------
# 2. GENERACIÓN DE DATOS
# --------------------------------------------------

@st.cache_data
def generar_datos():

    np.random.seed(42)

    productos = [
        "Portátil",
        "Ratón",
        "Teclado",
        "Monitor",
        "Impresora"
    ]

    n = 200

    df = pd.DataFrame({

        "Fecha": pd.date_range(
            start="2026-01-01",
            periods=n,
            freq="D"
        ),

        "Producto": np.random.choice(
            productos,
            size=n
        ),

        "Unidades": np.random.randint(
            1,
            10,
            size=n
        ),

        "Precio": np.random.choice(
            [20, 40, 80, 150, 800],
            size=n
        )
    })

    df["Importe"] = (
        df["Unidades"] * df["Precio"]
    )

    return df


# --------------------------------------------------
# 3. CARGA DE DATOS
# --------------------------------------------------

df = generar_datos()


# --------------------------------------------------
# 4. INTERFAZ PRINCIPAL
# --------------------------------------------------

st.title("📊 Dashboard de ventas")

st.write(
    "Aplicación interactiva para analizar "
    "información comercial."
)

st.divider()


# --------------------------------------------------
# 5. FILTROS
# --------------------------------------------------

st.sidebar.header("Filtros")

productos_disponibles = [
    "Todos"
] + sorted(
    df["Producto"].unique().tolist()
)

producto_seleccionado = st.sidebar.selectbox(
    "Selecciona un producto",
    productos_disponibles
)


# Filtrar DataFrame
if producto_seleccionado == "Todos":

    df_filtrado = df.copy()

else:

    df_filtrado = df[
        df["Producto"] == producto_seleccionado
    ].copy()


# --------------------------------------------------
# 6. INDICADORES
# --------------------------------------------------

ventas_totales = df_filtrado["Importe"].sum()

unidades_totales = df_filtrado["Unidades"].sum()

operaciones = len(df_filtrado)

ticket_medio = (
    ventas_totales / operaciones
    if operaciones > 0
    else 0
)


st.subheader("Indicadores comerciales")


col1, col2, col3, col4 = st.columns(4)


col1.metric(
    "Ventas totales",
    f"{ventas_totales:,.2f} €"
)

col2.metric(
    "Unidades vendidas",
    int(unidades_totales)
)

col3.metric(
    "Operaciones",
    operaciones
)

col4.metric(
    "Ticket medio",
    f"{ticket_medio:,.2f} €"
)


st.divider()


# --------------------------------------------------
# 7. GRÁFICO DE VENTAS
# --------------------------------------------------

st.subheader("Evolución de las ventas")


ventas_fecha = (
    df_filtrado
    .groupby("Fecha")["Importe"]
    .sum()
    .sort_index()
)


st.line_chart(
    ventas_fecha,
    x_label="Fecha",
    y_label="Importe (€)"
)


# --------------------------------------------------
# 8. ANÁLISIS POR PRODUCTO
# --------------------------------------------------

st.subheader("Ventas por producto")


ventas_producto = (
    df_filtrado
    .groupby("Producto")["Importe"]
    .sum()
    .sort_values(ascending=False)
)


st.bar_chart(
    ventas_producto,
    x_label="Producto",
    y_label="Ventas (€)"
)


# --------------------------------------------------
# 9. TABLA DE DATOS
# --------------------------------------------------

st.subheader("Detalle de operaciones")


st.dataframe(
    df_filtrado,
    use_container_width=True
)


# --------------------------------------------------
# 10. FORMULARIO PARA NUEVAS VENTAS
# --------------------------------------------------

st.divider()

st.subheader("Registrar nueva venta")


with st.form("nueva_venta"):

    nuevo_producto = st.selectbox(
        "Producto",
        [
            "Portátil",
            "Ratón",
            "Teclado",
            "Monitor",
            "Impresora"
        ]
    )

    nuevas_unidades = st.number_input(
        "Unidades",
        min_value=1,
        value=1
    )

    nuevo_precio = st.number_input(
        "Precio unitario",
        min_value=0.01,
        value=20.0
    )

    registrar = st.form_submit_button(
        "Registrar venta"
    )


if registrar:

    nueva_venta = pd.DataFrame({

        "Fecha": [pd.Timestamp.today()],

        "Producto": [nuevo_producto],

        "Unidades": [nuevas_unidades],

        "Precio": [nuevo_precio],

        "Importe": [
            nuevas_unidades * nuevo_precio
        ]

    })

    st.session_state["nueva_venta"] = nueva_venta

    st.success(
        "Venta registrada en la sesión. "
        "Los datos originales no se han modificado."
    )

    st.dataframe(nueva_venta)