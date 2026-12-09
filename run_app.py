
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
import io

# ============================================================
# CONFIGURACIÓN
# ============================================================

st.set_page_config(
    page_title="Optimización de recogida",
    page_icon="🚛",
    layout="wide"
)

CARPETA = Path(__file__).resolve().parent

st.title("🚛 Dashboard de optimización de recogida")
st.markdown(
    "Comparación de los escenarios 1 y 2 de recogida "
    "de contenedores mediante vehículos TEX y ACE."
)

# ============================================================
# CARGA DE LOS CUATRO CSV
# ============================================================

def cargar_csv(nombre):
    ruta = CARPETA / nombre

    if not ruta.exists():
        return None

    try:
        return pd.read_csv(
            ruta,
            sep=None,
            engine="python",
            encoding="utf-8-sig"
        )
    except UnicodeDecodeError:
        return pd.read_csv(
            ruta,
            sep=None,
            engine="python",
            encoding="latin-1"
        )


df_viajes1 = cargar_csv("viajes_escenario1.csv")
df_paradas1 = cargar_csv("paradas_escenario1.csv")

df_viajes2 = cargar_csv("viajes_escenario2.csv")
df_paradas2 = cargar_csv("paradas_escenario2.csv")


# ============================================================
# COMPROBACIÓN DE ARCHIVOS
# ============================================================

archivos = {
    "viajes_escenario1.csv": df_viajes1,
    "paradas_escenario1.csv": df_paradas1,
    "viajes_escenario2.csv": df_viajes2,
    "paradas_escenario2.csv": df_paradas2
}

st.sidebar.header("📂 Archivos")

for nombre, df in archivos.items():
    if df is not None:
        st.sidebar.success(f"✓ {nombre}")
    else:
        st.sidebar.error(f"✗ {nombre}")

if any(df is None for df in archivos.values()):
    st.error(
        "No se han encontrado todos los CSV. "
        "Comprueba que están en la misma carpeta que run_app.py."
    )
    st.stop()


# ============================================================
# VALIDACIÓN DE COLUMNAS
# ============================================================

columnas_viajes = [
    "vehiculo",
    "viaje",
    "salida",
    "regreso",
    "ruta",
    "contenedores",
    "kg",
    "km",
    "coste"
]

columnas_paradas = [
    "vehiculo",
    "viaje",
    "contenedor",
    "llegada",
    "inicio_servicio",
    "fin_servicio",
    "km_tramo"
]

for nombre, df in [
    ("viajes_escenario1.csv", df_viajes1),
    ("viajes_escenario2.csv", df_viajes2)
]:
    faltan = [
        c for c in columnas_viajes
        if c not in df.columns
    ]

    if faltan:
        st.error(f"En {nombre} faltan las columnas: {faltan}")
        st.stop()

for nombre, df in [
    ("paradas_escenario1.csv", df_paradas1),
    ("paradas_escenario2.csv", df_paradas2)
]:
    faltan = [
        c for c in columnas_paradas
        if c not in df.columns
    ]

    if faltan:
        st.error(f"En {nombre} faltan las columnas: {faltan}")
        st.stop()


# ============================================================
# CONVERSIÓN DE TIPOS
# ============================================================

columnas_numericas_viajes = [
    "viaje", "contenedores", "kg", "km", "coste"
]

columnas_numericas_paradas = [
    "viaje", "km_tramo"
]

for df in [df_viajes1, df_viajes2]:
    for col in columnas_numericas_viajes:
        df[col] = pd.to_numeric(df[col], errors="coerce")

for df in [df_paradas1, df_paradas2]:
    for col in columnas_numericas_paradas:
        df[col] = pd.to_numeric(df[col], errors="coerce")


# ============================================================
# FUNCIONES DE CÁLCULO
# ============================================================

def calcular_metricas(viajes, paradas):

    return {
        "Vehículos": viajes["vehiculo"].nunique(),

        "Viajes": len(
            viajes[["vehiculo", "viaje"]].drop_duplicates()
        ),

        "Contenedores": viajes["contenedores"].sum(),

        "Kilogramos": viajes["kg"].sum(),

        "Kilómetros": viajes["km"].sum(),

        "Coste": viajes["coste"].sum(),

        "Paradas": len(paradas)
    }


def filtrar_vehiculos(df, seleccionados):

    return df[
        df["vehiculo"].astype(str).isin(seleccionados)
    ].copy()


def tabla_comparacion(m1, m2):

    return pd.DataFrame({
        "Indicador": list(m1.keys()),
        "Escenario 1": list(m1.values()),
        "Escenario 2": list(m2.values())
    })


def grafico_por_vehiculo(viajes, columna, titulo):

    datos = (
        viajes.groupby("vehiculo", as_index=False)[columna]
        .sum()
    )

    fig = px.bar(
        datos,
        x="vehiculo",
        y=columna,
        color="vehiculo",
        text_auto=".2f",
        title=titulo
    )

    return fig


def mostrar_viaje_detallado(viajes, paradas, escenario):

    st.subheader(f"Detalle de viajes - {escenario}")

    opciones = (
        viajes[["vehiculo", "viaje"]]
        .drop_duplicates()
        .sort_values(["vehiculo", "viaje"])
    )

    opciones["seleccion"] = (
        opciones["vehiculo"].astype(str)
        + " - Viaje "
        + opciones["viaje"].astype(str)
    )

    seleccion = st.selectbox(
        "Seleccionar viaje",
        opciones["seleccion"].tolist(),
        key=f"viaje_{escenario}"
    )

    fila = opciones[
        opciones["seleccion"] == seleccion
    ].iloc[0]

    vehiculo = fila["vehiculo"]
    numero = fila["viaje"]

    detalle_viaje = viajes[
        (viajes["vehiculo"] == vehiculo)
        & (viajes["viaje"] == numero)
    ]

    detalle_paradas = paradas[
        (paradas["vehiculo"] == vehiculo)
        & (paradas["viaje"] == numero)
    ].copy()

    if not detalle_viaje.empty:

        info = detalle_viaje.iloc[0]

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Vehículo", str(vehiculo))
        c2.metric("Salida", str(info["salida"]))
        c3.metric("Regreso", str(info["regreso"]))
        c4.metric("Contenedores", int(info["contenedores"]))

        c5, c6, c7 = st.columns(3)

        c5.metric("Kilogramos", f'{info["kg"]:,.2f}')
        c6.metric("Kilómetros", f'{info["km"]:,.2f}')
        c7.metric("Coste", f'{info["coste"]:,.2f}')

        st.write("**Secuencia de la ruta:**")
        st.info(str(info["ruta"]))

    st.write("**Orden de recogida y horarios:**")

    detalle_paradas = detalle_paradas.sort_values(
        "llegada"
    )

    st.dataframe(
        detalle_paradas,
        use_container_width=True,
        hide_index=True
    )

    if not detalle_paradas.empty:

        fig = px.bar(
            detalle_paradas,
            x="contenedor",
            y="km_tramo",
            color="vehiculo",
            title="Kilómetros de cada tramo",
            labels={
                "contenedor": "Contenedor",
                "km_tramo": "Kilómetros del tramo"
            }
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )


# ============================================================
# FILTRO DE VEHÍCULOS
# ============================================================

st.sidebar.divider()
st.sidebar.header("🔎 Filtros")

vehiculos = sorted(
    set(df_viajes1["vehiculo"].dropna().astype(str))
    | set(df_viajes2["vehiculo"].dropna().astype(str))
)

seleccionados = st.sidebar.multiselect(
    "Vehículos",
    vehiculos,
    default=vehiculos
)

v1 = filtrar_vehiculos(df_viajes1, seleccionados)
p1 = filtrar_vehiculos(df_paradas1, seleccionados)

v2 = filtrar_vehiculos(df_viajes2, seleccionados)
p2 = filtrar_vehiculos(df_paradas2, seleccionados)

m1 = calcular_metricas(v1, p1)
m2 = calcular_metricas(v2, p2)

comparacion = tabla_comparacion(m1, m2)


# ============================================================
# PESTAÑAS
# ============================================================

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Resumen",
    "🚛 Escenario 1",
    "🚚 Escenario 2",
    "📈 Comparación",
    "🕒 Rutas y horarios"
])


# ============================================================
# PESTAÑA 1: RESUMEN
# ============================================================

with tab1:

    st.header("Resumen de resultados")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Viajes escenario 1", m1["Viajes"])
    c2.metric("Viajes escenario 2", m2["Viajes"])
    c3.metric("Paradas escenario 1", m1["Paradas"])
    c4.metric("Paradas escenario 2", m2["Paradas"])

    st.divider()

    st.subheader("Indicadores generales")

    st.dataframe(
        comparacion,
        use_container_width=True,
        hide_index=True
    )

    col1, col2 = st.columns(2)

    with col1:

        fig = px.bar(
            comparacion,
            x="Indicador",
            y=["Escenario 1", "Escenario 2"],
            barmode="group",
            title="Comparación de indicadores"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with col2:

        fig = px.bar(
            pd.DataFrame({
                "Escenario": ["Escenario 1", "Escenario 2"],
                "Coste": [m1["Coste"], m2["Coste"]]
            }),
            x="Escenario",
            y="Coste",
            color="Escenario",
            text_auto=".2f",
            title="Coste total"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )


# ============================================================
# PESTAÑA 2: ESCENARIO 1
# ============================================================

with tab2:

    st.header("🚛 Escenario 1")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Vehículos", m1["Vehículos"])
    c2.metric("Viajes", m1["Viajes"])
    c3.metric("Contenedores", f'{m1["Contenedores"]:,.0f}')
    c4.metric("Kilómetros", f'{m1["Kilómetros"]:,.2f}')

    c5, c6, c7 = st.columns(3)

    c5.metric("Kilogramos", f'{m1["Kilogramos"]:,.2f}')
    c6.metric("Coste", f'{m1["Coste"]:,.2f}')
    c7.metric("Paradas", m1["Paradas"])

    st.divider()

    st.subheader("Tabla de viajes")

    st.dataframe(
        v1,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Kilómetros por vehículo")

    st.plotly_chart(
        grafico_por_vehiculo(
            v1,
            "km",
            "Kilómetros recorridos por vehículo"
        ),
        use_container_width=True
    )

    st.subheader("Coste por vehículo")

    st.plotly_chart(
        grafico_por_vehiculo(
            v1,
            "coste",
            "Coste por vehículo"
        ),
        use_container_width=True
    )

    st.subheader("Kilogramos por vehículo")

    st.plotly_chart(
        grafico_por_vehiculo(
            v1,
            "kg",
            "Kilogramos recogidos por vehículo"
        ),
        use_container_width=True
    )


# ============================================================
# PESTAÑA 3: ESCENARIO 2
# ============================================================

with tab3:

    st.header("🚚 Escenario 2")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Vehículos", m2["Vehículos"])
    c2.metric("Viajes", m2["Viajes"])
    c3.metric("Contenedores", f'{m2["Contenedores"]:,.0f}')
    c4.metric("Kilómetros", f'{m2["Kilómetros"]:,.2f}')

    c5, c6, c7 = st.columns(3)

    c5.metric("Kilogramos", f'{m2["Kilogramos"]:,.2f}')
    c6.metric("Coste", f'{m2["Coste"]:,.2f}')
    c7.metric("Paradas", m2["Paradas"])

    st.divider()

    st.subheader("Tabla de viajes")

    st.dataframe(
        v2,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Kilómetros por vehículo")

    st.plotly_chart(
        grafico_por_vehiculo(
            v2,
            "km",
            "Kilómetros recorridos por vehículo"
        ),
        use_container_width=True
    )

    st.subheader("Coste por vehículo")

    st.plotly_chart(
        grafico_por_vehiculo(
            v2,
            "coste",
            "Coste por vehículo"
        ),
        use_container_width=True
    )

    st.subheader("Kilogramos por vehículo")

    st.plotly_chart(
        grafico_por_vehiculo(
            v2,
            "kg",
            "Kilogramos recogidos por vehículo"
        ),
        use_container_width=True
    )


# ============================================================
# PESTAÑA 4: COMPARACIÓN
# ============================================================

with tab4:

    st.header("📈 Comparación de escenarios")

    st.dataframe(
        comparacion,
        use_container_width=True,
        hide_index=True
    )

    indicador = st.selectbox(
        "Selecciona el indicador",
        [
            "Viajes",
            "Contenedores",
            "Kilogramos",
            "Kilómetros",
            "Coste",
            "Paradas"
        ]
    )

    fila = comparacion[
        comparacion["Indicador"] == indicador
    ].iloc[0]

    fig = px.bar(
        pd.DataFrame({
            "Escenario": ["Escenario 1", "Escenario 2"],
            "Valor": [
                fila["Escenario 1"],
                fila["Escenario 2"]
            ]
        }),
        x="Escenario",
        y="Valor",
        color="Escenario",
        text_auto=".2f",
        title=f"Comparación de {indicador.lower()}"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    diferencia = (
        fila["Escenario 2"] - fila["Escenario 1"]
    )

    st.metric(
        "Diferencia escenario 2 - escenario 1",
        f"{diferencia:,.2f}"
    )

    if fila["Escenario 1"] != 0:

        porcentaje = (
            diferencia / fila["Escenario 1"]
        ) * 100

        st.write(
            f"Variación porcentual: {porcentaje:.2f}%"
        )


# ============================================================
# PESTAÑA 5: RUTAS Y HORARIOS
# ============================================================

with tab5:

    st.header("🕒 Rutas y horarios de recogida")

    escenario = st.radio(
        "Seleccionar escenario",
        ["Escenario 1", "Escenario 2"],
        horizontal=True
    )

    if escenario == "Escenario 1":

        mostrar_viaje_detallado(
            v1,
            p1,
            "escenario1"
        )

    else:

        mostrar_viaje_detallado(
            v2,
            p2,
            "escenario2"
        )


# ============================================================
# EXPORTACIÓN
# ============================================================

st.divider()

st.header("📥 Descargar resultados")

st.download_button(
    "Descargar comparación CSV",
    data=comparacion.to_csv(
        index=False
    ).encode("utf-8-sig"),
    file_name="comparacion_escenarios.csv",
    mime="text/csv"
)

buffer = io.BytesIO()

with pd.ExcelWriter(
    buffer,
    engine="openpyxl"
) as writer:

    df_viajes1.to_excel(
        writer,
        sheet_name="Viajes_Escenario1",
        index=False
    )

    df_paradas1.to_excel(
        writer,
        sheet_name="Paradas_Escenario1",
        index=False
    )

    df_viajes2.to_excel(
        writer,
        sheet_name="Viajes_Escenario2",
        index=False
    )

    df_paradas2.to_excel(
        writer,
        sheet_name="Paradas_Escenario2",
        index=False
    )

    comparacion.to_excel(
        writer,
        sheet_name="Comparacion",
        index=False
    )

st.download_button(
    "Descargar informe Excel",
    data=buffer.getvalue(),
    file_name="informe_optimizacion.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)

st.caption(
    "Dashboard de optimización de recogida de contenedores."
)
