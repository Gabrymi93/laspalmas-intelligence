"""
Vivienda — Alquiler SERPAVI, compraventas registradas y viviendas vacacionales.
"""
import json
import os
import sys

import pandas as pd
import plotly.express as px
import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.queries import (
    compraventas_precio_evolucion,
    esfuerzo_alquiler_secciones,
    presion_habitacional_secciones,
    serpavi_alquiler_evolucion,
    serpavi_alquiler_por_distrito,
    viviendas_vacacionales_por_barrio,
    viviendas_vacacionales_postal,
    viviendas_vacacionales_resumen,
)
from utils.sources import latest_period

st.set_page_config(page_title="Vivienda — LPGC", page_icon="🏠", layout="wide")
st.title("🏠 Vivienda")

# ── Datos base ──────────────────────────────────────────────────────────
df_evol = serpavi_alquiler_evolucion()
df_dist = serpavi_alquiler_por_distrito()
df_esfuerzo = esfuerzo_alquiler_secciones()
df_compra = compraventas_precio_evolucion()
df_vv = viviendas_vacacionales_postal()
df_vv_res = viviendas_vacacionales_resumen()
df_presion = presion_habitacional_secciones()
df_barrios_vv = viviendas_vacacionales_por_barrio()

ultimo = df_evol.iloc[-1]
esfuerzo_mediano = float(df_esfuerzo["esfuerzo_pct"].median())
vv = df_vv_res.iloc[0]
corte_vv = latest_period("registro-viviendas-vacacionales") or "último corte"
anio_min = int(df_evol["year"].min())
anio_max = int(df_evol["year"].max())
vv_total = int(vv["viviendas"])
vv_en_gc = int(vv["coord_en_gran_canaria"])
pct_en_gc = round(100.0 * vv_en_gc / vv_total, 1) if vv_total else 0.0


def _fmt_int(valor: int) -> str:
    return f"{valor:,}".replace(",", ".")


# ── KPIs ────────────────────────────────────────────────────────────────
c1, c2, c3, c4 = st.columns(4)
c1.metric(
    f"Alquiler mediano secciones ({int(ultimo['year'])})",
    f"{ultimo['mediana_secciones']:.2f} €/m²/mes",
    help="Mediana de las medianas seccionales SERPAVI (vivienda colectiva); no es la mediana municipal oficial.",
)
c2.metric(
    "Esfuerzo de alquiler mediano",
    f"{esfuerzo_mediano:.1f}%",
    help="Alquiler mensual mediano × 12 / renta neta media del hogar por sección (SERPAVI + ISTAC).",
)
c3.metric(
    "Viviendas vacacionales registradas",
    _fmt_int(vv_total),
    help=f"Corte {corte_vv}; lat/lon válidas en {vv['pct_con_coordenadas']:.1f}% y dentro de Gran Canaria en {pct_en_gc:.1f}%.",
)
c4.metric("Plazas VV registradas", _fmt_int(int(vv["plazas"])))

st.divider()

# ── Evolución del alquiler por secciones ────────────────────────────────
st.subheader(f"📈 Alquiler declarado por secciones censales ({anio_min}-{anio_max})")
fig1 = px.line(
    df_evol, x="year", y="mediana_secciones", markers=True,
    labels={"year": "Año", "mediana_secciones": "€/m²/mes (mediana secciones)"},
    color_discrete_sequence=["#3b82f6"],
)
fig1.update_layout(margin=dict(l=0, r=0, t=10, b=0), height=360)
st.plotly_chart(fig1, width="stretch")
st.caption(
    "SERPAVI (MIVAU): cánones declarados de vivienda habitual, vivienda colectiva. "
    "La línea es la mediana de las medianas seccionales, no la mediana municipal."
)

# ── Alquiler por distrito y esfuerzo ────────────────────────────────────
col_a, col_b = st.columns(2)

with col_a:
    st.subheader("🏘️ Alquiler por distrito (último año)")
    df_dist_plot = df_dist.copy()
    df_dist_plot["distrito_corto"] = df_dist_plot["distrito"].str.split(" - ").str[0]
    fig2 = px.bar(
        df_dist_plot.sort_values("alquiler_m2_med_pond"), x="alquiler_m2_med_pond", y="distrito_corto",
        orientation="h", text_auto=".2f", color="alquiler_m2_med_pond",
        color_continuous_scale=["#0ea5e9", "#ef4444"],
        labels={"alquiler_m2_med_pond": "€/m²/mes (media ponderada)", "distrito_corto": ""},
    )
    fig2.update_layout(margin=dict(l=0, r=0, t=10, b=0), height=340, coloraxis_showscale=False)
    st.plotly_chart(fig2, width="stretch")

with col_b:
    st.subheader("💸 Esfuerzo de alquiler por sección (top 10)")
    top = df_esfuerzo.head(10).copy()
    top["seccion"] = top["distrito"].str.split(" - ").str[0] + " · " + top["seccion_code"]
    fig3 = px.bar(
        top.sort_values("esfuerzo_pct"), x="esfuerzo_pct", y="seccion",
        orientation="h", text_auto=".1f", color="esfuerzo_pct",
        color_continuous_scale=["#f59e0b", "#dc2626"],
        labels={"esfuerzo_pct": "% renta neta del hogar", "seccion": ""},
    )
    fig3.update_layout(margin=dict(l=0, r=0, t=10, b=0), height=340, coloraxis_showscale=False)
    st.plotly_chart(fig3, width="stretch")

# ── Compraventas registradas ────────────────────────────────────────────
st.subheader("🏦 Precio declarado de compraventa residencial (€/m²)")
df_compra_largo = df_compra.melt(
    id_vars=["periodo"],
    value_vars=["las_palmas", "canarias", "espana"],
    var_name="ambito",
    value_name="eur_m2",
)
df_compra_largo["ambito"] = df_compra_largo["ambito"].map(
    {"las_palmas": "Las Palmas (provincia)", "canarias": "Canarias", "espana": "España"}
)
fig4 = px.line(
    df_compra_largo, x="periodo", y="eur_m2", color="ambito", markers=True,
    labels={"periodo": "", "eur_m2": "€/m²", "ambito": ""},
    color_discrete_map={
        "Las Palmas (provincia)": "#2563eb",
        "Canarias": "#16a34a",
        "España": "#6b7280",
    },
)
fig4.update_layout(
    margin=dict(l=0, r=0, t=10, b=0), height=360,
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
)
st.plotly_chart(fig4, width="stretch")
st.caption(
    "Colegio de Registradores (open data). Precio declarado en escritura, no precio de oferta; "
    "la ficha oficial habla de compraventas trimestrales, pero viviendas_num parece acumulado móvil de 12 meses (coincide con el informe ERI); confirmar con la fuente."
)

# ── Mapa de presión habitacional por sección censal ─────────────────────
st.subheader("🗺️ Mapa de presión habitacional por sección censal")
metricos = {
    "Índice de presión (0-100)": "indice_presion",
    "Esfuerzo de alquiler (%)": "esfuerzo_pct",
    "VV georreferenciadas por 1.000 hab.": "vv_georreferenciadas_por_1000_hab",
}
metric_label = st.selectbox("Indicador del mapa", list(metricos), index=0)
metric_col = metricos[metric_label]
df_mapa = df_presion.dropna(subset=[metric_col]).copy()


def _fmt_dato(valor, sufijo: str = "", decimales: int = 1) -> str:
    if pd.isna(valor):
        return "s/d"
    if decimales == 0:
        return f"{valor:.0f}{sufijo}"
    return f"{valor:.{decimales}f}{sufijo}"


df_mapa["Distrito"] = df_mapa["distrito_label"].str.split(" - ").str[0]
df_mapa["Población"] = df_mapa["poblacion"].map(lambda v: _fmt_int(int(v)))
df_mapa["VV georreferenciadas"] = df_mapa["vv_georreferenciadas"].astype(int)
df_mapa["VV / 1.000 hab."] = df_mapa["vv_georreferenciadas_por_1000_hab"].map(lambda v: _fmt_dato(v))
df_mapa["Alquiler mensual (€)"] = df_mapa["alquiler_mes_med"].map(lambda v: _fmt_dato(v, decimales=0))
df_mapa["Esfuerzo (%)"] = df_mapa["esfuerzo_pct"].map(lambda v: _fmt_dato(v))
df_mapa["Índice de presión"] = df_mapa["indice_presion"].map(lambda v: _fmt_dato(v))

features = [
    {
        "type": "Feature",
        "id": row["seccion_code"],
        "properties": {"seccion_code": row["seccion_code"]},
        "geometry": json.loads(row["geojson"]),
    }
    for _, row in df_mapa.iterrows()
]
geojson = {"type": "FeatureCollection", "features": features}

fig_mapa = px.choropleth_map(
    df_mapa,
    geojson=geojson,
    locations="seccion_code",
    featureidkey="properties.seccion_code",
    color=metric_col,
    hover_name="seccion_label",
    hover_data={
        "Distrito": True,
        "Población": True,
        "VV georreferenciadas": True,
        "VV / 1.000 hab.": True,
        "Alquiler mensual (€)": True,
        "Esfuerzo (%)": True,
        "Índice de presión": True,
    },
    color_continuous_scale=["#22c55e", "#eab308", "#f59e0b", "#ef4444"],
    opacity=0.65,
    zoom=11.5,
    center={"lat": 28.12, "lon": -15.43},
    map_style="carto-darkmatter",
    labels={metric_col: metric_label},
)
fig_mapa.update_layout(
    margin=dict(l=0, r=0, t=0, b=0),
    height=600,
    coloraxis_colorbar=dict(title=metric_label),
)
st.plotly_chart(fig_mapa, width="stretch")

vv_asignadas = int(df_presion["vv_georreferenciadas"].sum())
pct_asignadas = round(100.0 * vv_asignadas / vv_total, 1) if vv_total else 0.0
st.caption(
    f"Se muestran {len(df_mapa)} de {len(df_presion)} secciones con dato para este indicador. "
    "Índice de presión (0–100): media de percentiles de esfuerzo de alquiler "
    "(SERPAVI 2023 × renta ISTAC 2023) y VV georreferenciadas por 1.000 habitantes "
    "(población 2022); las secciones sin ambos datos no tienen índice. "
    f"De las {_fmt_int(vv_total)} VV del registro, {_fmt_int(vv_en_gc)} tienen coordenadas "
    f"dentro de Gran Canaria y {_fmt_int(vv_asignadas)} se asignan a una sección de LPGC "
    f"({pct_asignadas:.1f}% del total del registro); el resto no se reparte, así que la "
    "densidad de VV georreferenciadas es un mínimo territorial."
)

# ── Viviendas vacacionales registradas ──────────────────────────────────
st.subheader("🏖️ Viviendas vacacionales registradas: código postal y barrios")
col_vv, col_bar = st.columns(2)

with col_vv:
    st.markdown("**Top 15 códigos postales**")
    df_vv_plot = df_vv.head(15).sort_values("viviendas", ascending=True).copy()
    df_vv_plot["codigo_postal"] = df_vv_plot["codigo_postal"].astype(str)
    fig5 = px.bar(
        df_vv_plot, x="viviendas", y="codigo_postal",
        orientation="h", text_auto=True, color="plazas",
        color_continuous_scale=["#99f6e4", "#0f766e"],
        labels={"viviendas": "Viviendas registradas", "codigo_postal": "Código postal", "plazas": "Plazas"},
    )
    fig5.update_traces(textposition="outside", cliponaxis=False)
    fig5.update_layout(
        margin=dict(l=0, r=0, t=10, b=0), height=420, coloraxis_showscale=False,
        xaxis_title="Viviendas registradas",
        yaxis=dict(
            title="Código postal",
            type="category",
            categoryorder="array",
            categoryarray=df_vv_plot["codigo_postal"].tolist(),
        ),
    )
    st.plotly_chart(fig5, width="stretch")

with col_bar:
    st.markdown("**Top 10 barrios (VV georreferenciadas)**")
    df_bar_plot = df_barrios_vv.head(10).sort_values("vv_georreferenciadas", ascending=True).copy()
    fig6 = px.bar(
        df_bar_plot, x="vv_georreferenciadas", y="barrio",
        orientation="h", text_auto=True, color="vv_georreferenciadas",
        color_continuous_scale=["#99f6e4", "#0f766e"],
        labels={"vv_georreferenciadas": "VV georreferenciadas", "barrio": ""},
    )
    fig6.update_traces(textposition="outside", cliponaxis=False)
    fig6.update_layout(
        margin=dict(l=0, r=0, t=10, b=0), height=420, coloraxis_showscale=False,
        xaxis_title="VV georreferenciadas",
        yaxis=dict(
            title="",
            type="category",
            categoryorder="array",
            categoryarray=df_bar_plot["barrio"].tolist(),
        ),
    )
    st.plotly_chart(fig6, width="stretch")

st.caption(
    f"Registro General Turístico de Canarias (corte {corte_vv}). "
    f"{_fmt_int(vv_total)} viviendas únicas, {_fmt_int(int(vv['plazas']))} plazas; "
    f"{vv['pct_con_coordenadas']:.1f}% con lat/lon válidas y "
    f"{pct_en_gc:.1f}% dentro de Gran Canaria ({_fmt_int(vv_en_gc)}). "
    "Registrada ≠ activa: es stock autorizado, no anuncios activos."
)

st.info(
    """
    **Límites que hay que leer antes de usar los datos**
    - SERPAVI mide **cánones declarados** de vivienda habitual (fuentes fiscales):
      excluye alquileres no declarados, estacionales y turísticos.
    - Registradores mide **precios declarados de compraventa** a nivel
      provincial/autonómico/nacional; no tiene detalle de barrio.
    - El registro VV es **stock autorizado**, no oferta activa, y tiene una cuota
      alta de coordenadas ausentes o fuera de Gran Canaria.
    - El mapa de presión usa solo VV georreferenciadas y población 2022; el índice
      no cubre secciones sin alquiler/renta y la densidad de VV es un mínimo.
    - El indicador de esfuerzo es indicativo: compara alquiler mediano seccional y
      renta neta media del hogar, no el contrato o la familia individual.
    """
)
