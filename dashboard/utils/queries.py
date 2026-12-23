"""Centralized DuckDB queries for the dashboard.

I dataset migrati leggono dagli artifact del toolkit (`artifacts/`), gli altri
dal fallback legacy (`parquet/`). La scelta è esplicita nel modulo `sources`.
"""

import duckdb
import pandas as pd
from streamlit import cache_data

from utils.sources import artifact_source, legacy_source


def _connect() -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    con.execute("SET geometry_always_xy = true;")
    return con


@cache_data(ttl=3600)
def query(sql: str) -> pd.DataFrame:
    con = _connect()
    try:
        return con.execute(sql).fetchdf()
    finally:
        con.close()


def _artifact(slug: str, layer: str, filename: str) -> str:
    return artifact_source(slug, layer, filename)


# ── KPI ─────────────────────────────────────────────────────────────────


def kpi_poblacion() -> int:
    df = query(f"""SELECT poblacion as v FROM {
        _artifact("poblacion-serie-historica", "mart", "mart_poblacion_trend.parquet")
    }
        WHERE poblacion IS NOT NULL ORDER BY year DESC LIMIT 1""")
    return int(df["v"].iloc[0])


def kpi_paro() -> int:
    mart = _artifact("paro-sexo-edad", "mart", "mart_paro_trend.parquet")
    df = query(f"""SELECT round(avg(total)) as v FROM {mart}
        WHERE year=(SELECT max(year) FROM {mart})""")
    return int(df["v"].iloc[0])


def kpi_empresas() -> int:
    mart = _artifact("empresas-estrato", "mart", "mart_empresas_total.parquet")
    df = query(f"""SELECT round(total_empresas) as v FROM {mart}
        ORDER BY year DESC LIMIT 1""")
    return int(df["v"].iloc[0])


def kpi_ocupacion_hotelera() -> float:
    mart = _artifact("turismo-ocupacion-hotel", "mart", "mart_ocupacion_hotel.parquet")
    df = query(f"""SELECT round(ocupacion_pct, 1) as v FROM {mart}
        WHERE categoria_code='_T' ORDER BY year DESC LIMIT 1""")
    return float(df["v"].iloc[0])


# ── Overview ─────────────────────────────────────────────────────────────


def poblacion_trend() -> pd.DataFrame:
    return query(f"""SELECT year, round(poblacion) as poblacion
        FROM {_artifact("poblacion-serie-historica", "mart", "mart_poblacion_trend.parquet")}
        WHERE poblacion IS NOT NULL AND year>=1990 ORDER BY year""")


def paro_trend_total() -> pd.DataFrame:
    return query(f"""SELECT year as anno,
        round(avg(total)) as paro_total,
        round(avg(hombres)) as paro_hombres,
        round(avg(mujeres)) as paro_mujeres
        FROM {_artifact("paro-sexo-edad", "mart", "mart_paro_trend.parquet")}
        GROUP BY year ORDER BY anno""")


def paro_por_distrito() -> pd.DataFrame:
    return query(f"""SELECT label as distrito, tpar_t as tasa_paro, pact_t as activos
        FROM {legacy_source("geografia/dim_distritos.parquet")} ORDER BY tpar_t DESC""")


# ── Demografía ───────────────────────────────────────────────────────────


def evolucion_estructura_edad() -> pd.DataFrame:
    return query(f"""SELECT CAST(date AS VARCHAR) as date,
        poblacion_00a14, poblacion_15a64, poblacion_65mas, poblacion as total
        FROM {_artifact("indicadores-demograficos", "mart", "mart_indicadores_trend.parquet")}
        ORDER BY date""")


def envejecimiento_distritos() -> pd.DataFrame:
    return query(f"""SELECT label as distrito, pact_t_16a24 as jovenes, pact_t_55mas as mayores_55, pact_t as activos,
        round(pact_t_55mas*100.0/NULLIF(pact_t,0),1) as pct_55mas,
        round(pact_t_16a24*100.0/NULLIF(pact_t,0),1) as pct_jovenes,
        round(pact_t_55mas*100.0/NULLIF(pact_t_16a24,0),0) as indice_envejecimiento
        FROM {legacy_source("geografia/distritos_lpgc.parquet")} ORDER BY indice_envejecimiento DESC""")


def edad_media_secciones() -> float:
    df = query(f"""SELECT round(avg(poblacion_edad_media),1) as v
        FROM {legacy_source("poblacion/poblacion_secciones.parquet")}""")
    return float(df["v"].iloc[0])


def secciones_censales_map() -> pd.DataFrame:
    return query(f"""SELECT geocode, seccion_code, poblacion, poblacion_edad_media,
        poblacion_65mas, poblacion_00a14, superficie,
        round(poblacion/NULLIF(superficie,0),0) as densidad,
        round(poblacion_65mas*100.0/NULLIF(poblacion,0),1) as pct_mayores
        FROM {legacy_source("poblacion/poblacion_secciones.parquet")}""")


# ── Empleo ───────────────────────────────────────────────────────────────


def paro_mensual_sexo() -> pd.DataFrame:
    return query(f"""SELECT periodo_code as periodo, year as anno,
        hombres, mujeres, total
        FROM {_artifact("paro-sexo-edad", "mart", "mart_paro_trend.parquet")}
        ORDER BY periodo_code""")


def paro_por_edad_anios() -> pd.DataFrame:
    return query(f"""SELECT year as anno, edad_code, edad as edad_label, paro_medio
        FROM {_artifact("paro-sexo-edad", "mart", "mart_paro_edad.parquet")}
        WHERE year IN (2008,2013,2024)
        ORDER BY anno, edad_code""")


def paro_juvenil_barrios() -> pd.DataFrame:
    return query(f"""SELECT label as barrio, pact_t as activos,
        tpar_t as tasa_paro_general,
        round(ppar_t_16a24*100.0/NULLIF(pact_t_16a24,0),1) as tasa_paro_juvenil
        FROM {legacy_source("geografia/barrios_lpgc.parquet")}
        WHERE pact_t_16a24>0 AND ppar_t_16a24 IS NOT NULL ORDER BY tasa_paro_juvenil DESC""")


def barrios_paro_top10() -> pd.DataFrame:
    return query(f"""SELECT label as barrio, tpar_t as tasa_paro, pact_t as activos
        FROM {legacy_source("geografia/dim_barrios.parquet")}
        WHERE tpar_t IS NOT NULL ORDER BY tpar_t DESC LIMIT 10""")


# ── Economía ─────────────────────────────────────────────────────────────


def renta_por_distrito() -> pd.DataFrame:
    return query(f"""SELECT h.distrito_label as distrito,
        round(avg(r.sueldos),1) as sueldos,
        round(avg(r.pensiones),1) as pensiones,
        round(avg(r.prest_desempleo),1) as desempleo,
        round(avg(r.otros_ingresos),1) as otros
        FROM {_artifact("renta-secciones", "mart", "mart_renta_secciones.parquet")} r
        JOIN {legacy_source("geografia/dim_hierarchy.parquet")} h ON r.seccion_code=h.seccion_code
        WHERE r.year=2023 GROUP BY h.distrito_label ORDER BY h.distrito_label""")


def empresas_evolucion() -> pd.DataFrame:
    return query(f"""SELECT year, estrato_label, media_anual as media
        FROM {_artifact("empresas-estrato", "mart", "mart_empresas_estrato.parquet")}
        WHERE estrato_code!='_T' AND media_anual>0 ORDER BY year, estrato_label""")


def autonomos_trend() -> pd.DataFrame:
    return query(f"""SELECT year, round(autonomos) as autonomos
        FROM {_artifact("autonomos", "mart", "mart_autonomos_trend.parquet")}
        WHERE year IS NOT NULL ORDER BY year""")


def demanda_coworking() -> pd.DataFrame:
    autonomos = _artifact("autonomos", "mart", "mart_autonomos_trend.parquet")
    empresas = _artifact("empresas-estrato", "mart", "mart_empresas_estrato.parquet")
    poblacion = _artifact("poblacion-serie-historica", "mart", "mart_poblacion_trend.parquet")
    return query(f"""WITH a AS (SELECT year, round(autonomos) AS autonomos FROM {autonomos}),
        m AS (SELECT year, round(media_anual) AS micro FROM {empresas} WHERE estrato_code='1T9'),
        p AS (SELECT year, poblacion AS pop FROM {poblacion} WHERE poblacion IS NOT NULL)
        SELECT a.year, a.autonomos, m.micro, a.autonomos+m.micro as demanda, p.pop,
        round((a.autonomos+m.micro)*1000.0/p.pop,1) as por_mil_hab
        FROM a JOIN m ON a.year=m.year JOIN p ON a.year=p.year ORDER BY a.year""")


def autonomos_sectores() -> pd.DataFrame:
    mart = _artifact("autonomos-sectores", "mart", "mart_autonomos_sectores.parquet")
    return query(f"""SELECT sector, round(media_anual) as media
        FROM {mart}
        WHERE year=(SELECT max(year) FROM {mart})
        ORDER BY media_anual DESC LIMIT 15""")


# ── Turismo ──────────────────────────────────────────────────────────────


def ocupacion_hotelera() -> pd.DataFrame:
    return query(f"""SELECT year as anno,
        round(max(CASE WHEN categoria_code='ESTRELLAS_S1' THEN ocupacion_pct END),1) as bajas,
        round(max(CASE WHEN categoria_code='ESTRELLAS_S2' THEN ocupacion_pct END),1) as altas,
        round(max(CASE WHEN categoria_code='_T' THEN ocupacion_pct END),1) as total
        FROM {_artifact("turismo-ocupacion-hotel", "mart", "mart_ocupacion_hotel.parquet")}
        GROUP BY year ORDER BY anno""")


def pernottamenti_mensili() -> pd.DataFrame:
    return query(f"""SELECT year as anno, month as mese, round(pernottamenti) as pernoctaciones
        FROM {_artifact("turismo-pernottamenti", "mart", "mart_pernottamenti_mensile.parquet")}
        ORDER BY year, month""")


def spesa_per_paese() -> pd.DataFrame:
    mart = _artifact("turismo-spesa-paesi", "mart", "mart_spesa_paesi.parquet")
    return query(f"""SELECT paese, round(sum(spesa)/1e9,2) as miliardi_eur
        FROM {mart}
        WHERE year=(SELECT max(year) FROM {mart}) AND paese!='Total'
        GROUP BY paese ORDER BY miliardi_eur DESC""")


# ── Vivienda Vacacional ─────────────────────────────────────────────────


def vivienda_vacacional_trend() -> pd.DataFrame:
    return query(f"""SELECT printf('%04d-M%02d', year, month) as periodo,
        year as anno, month as mes,
        viviendas_disp, viviendas_reserv, plazas_disp,
        estancia_media, ingresos, tasa_reserva
        FROM {_artifact("turismo-vivienda-vacacional", "mart", "mart_vivienda_vacacional_mensile.parquet")}
        ORDER BY year, month""")


def vivienda_vacacional_estacionalidad() -> pd.DataFrame:
    return query(f"""SELECT month as mes, mes_label,
        viviendas_media, reserva_media, ingresos_media
        FROM {_artifact("turismo-vivienda-vacacional", "mart", "mart_vivienda_vacacional_estacional.parquet")}
        ORDER BY month""")


# ── Vivienda (alquiler, compraventa, registro VV) ────────────────────────


def serpavi_alquiler_evolucion() -> pd.DataFrame:
    mart = _artifact("serpavi-alquiler", "mart", "mart_serpavi_alquiler_secciones.parquet")
    return query(f"""SELECT year,
        count(*) FILTER (WHERE alquiler_m2_med IS NOT NULL) AS secciones,
        round(sum(n_testigos)) AS testigos,
        round(median(alquiler_m2_med), 2) AS mediana_secciones,
        round(median(alquiler_mes_med), 0) AS mediana_mes_secciones
        FROM {mart}
        WHERE tipo_vivienda='VC'
        GROUP BY year ORDER BY year""")


def serpavi_alquiler_por_distrito() -> pd.DataFrame:
    mart = _artifact("serpavi-alquiler", "mart", "mart_serpavi_alquiler_secciones.parquet")
    return query(f"""SELECT h.distrito_label AS distrito,
        count(*) AS secciones,
        sum(s.n_testigos) AS testigos,
        round(sum(s.alquiler_m2_med * s.n_testigos) / NULLIF(sum(s.n_testigos), 0), 2) AS alquiler_m2_med_pond,
        round(sum(s.alquiler_mes_med * s.n_testigos) / NULLIF(sum(s.n_testigos), 0), 0) AS alquiler_mes_med_pond
        FROM {mart} s
        JOIN {legacy_source("geografia/dim_hierarchy.parquet")} h ON s.seccion_code=h.seccion_code
        WHERE s.year=(SELECT max(year) FROM {mart})
          AND s.tipo_vivienda='VC'
          AND s.alquiler_m2_med IS NOT NULL
          AND s.n_testigos>0
        GROUP BY h.distrito_label
        ORDER BY alquiler_m2_med_pond DESC""")


def esfuerzo_alquiler_secciones() -> pd.DataFrame:
    alquiler = _artifact("serpavi-alquiler", "mart", "mart_serpavi_alquiler_secciones.parquet")
    renta = _artifact("renta-media-secciones", "mart", "mart_renta_media_secciones.parquet")
    return query(f"""WITH alq AS (
            SELECT * FROM {alquiler} WHERE tipo_vivienda='VC' AND alquiler_mes_med IS NOT NULL
        ),
        ren AS (SELECT * FROM {renta})
        SELECT s.seccion_code,
            h.distrito_label AS distrito,
            s.year,
            s.alquiler_mes_med,
            r.renta_neta_media_hogar,
            round(100.0 * s.alquiler_mes_med * 12 / NULLIF(r.renta_neta_media_hogar, 0), 1) AS esfuerzo_pct
        FROM alq s
        JOIN ren r ON s.seccion_code=r.seccion_code AND r.year=s.year
        JOIN {legacy_source("geografia/dim_hierarchy.parquet")} h ON s.seccion_code=h.seccion_code
        WHERE s.year=(SELECT max(year) FROM ren)
          AND r.renta_neta_media_hogar>0
        ORDER BY esfuerzo_pct DESC""")


def compraventas_precio_evolucion() -> pd.DataFrame:
    mart = _artifact("registradores-compraventas", "mart", "mart_compraventas_residencial.parquet")
    return query(f"""SELECT year, quarter, periodo,
        max(CASE WHEN ambito='provincia' THEN viviendas_precio_m2 END) AS las_palmas,
        max(CASE WHEN ambito='comunidad' THEN viviendas_precio_m2 END) AS canarias,
        max(CASE WHEN ambito='nacional' THEN viviendas_precio_m2 END) AS espana,
        max(CASE WHEN ambito='provincia' THEN viviendas_num END) AS las_palmas_transacciones
        FROM {mart}
        GROUP BY year, quarter, periodo
        ORDER BY year, quarter""")


def viviendas_vacacionales_postal() -> pd.DataFrame:
    mart = _artifact("registro-viviendas-vacacionales", "mart", "mart_viviendas_vacacionales_postal.parquet")
    return query(f"""SELECT codigo_postal, viviendas, plazas,
        con_coordenadas, coord_en_gran_canaria, pct_con_coordenadas
        FROM {mart}
        ORDER BY viviendas DESC, codigo_postal""")


def viviendas_vacacionales_resumen() -> pd.DataFrame:
    mart = _artifact("registro-viviendas-vacacionales", "mart", "mart_viviendas_vacacionales_resumen.parquet")
    geocod = legacy_source("vivienda/viviendas_vacacionales_geocodificadas.parquet")
    return query(f"""WITH resumen AS (SELECT viviendas, plazas FROM {mart}),
        geo AS (
            SELECT count(*) AS total,
                count(*) FILTER (WHERE latitud_final IS NOT NULL) AS con_coordenadas,
                count(*) FILTER (WHERE coord_en_gran_canaria) AS coord_en_gran_canaria,
                count(*) FILTER (WHERE origen_coordenada='geocodificada') AS geocodificadas,
                count(*) FILTER (WHERE origen_coordenada='sin_coordenada') AS sin_coordenada
            FROM {geocod}
        )
        SELECT r.viviendas, r.plazas, g.con_coordenadas, g.coord_en_gran_canaria,
            g.geocodificadas, g.sin_coordenada,
            round(100.0 * g.con_coordenadas / NULLIF(g.total, 0), 1) AS pct_con_coordenadas,
            round(100.0 * g.coord_en_gran_canaria / NULLIF(g.total, 0), 1) AS pct_en_gran_canaria
        FROM resumen r CROSS JOIN geo g""")


def presion_habitacional_secciones() -> pd.DataFrame:
    vv_geocod = legacy_source("vivienda/viviendas_vacacionales_geocodificadas.parquet")
    alquiler = _artifact("serpavi-alquiler", "mart", "mart_serpavi_alquiler_secciones.parquet")
    renta = _artifact("renta-media-secciones", "mart", "mart_renta_media_secciones.parquet")
    secciones = legacy_source("geografia/secciones_lpgc.parquet")
    dim_secciones = legacy_source("geografia/dim_secciones.parquet")
    hierarchy = legacy_source("geografia/dim_hierarchy.parquet")
    poblacion = legacy_source("poblacion/poblacion_secciones.parquet")
    return query(f"""
        WITH vv_pts AS (
            SELECT establecimiento_id, ST_Point(longitud_final, latitud_final) AS geom
            FROM {vv_geocod}
            WHERE latitud_final IS NOT NULL AND longitud_final IS NOT NULL AND coord_en_gran_canaria
        ),
        vv_sec AS (
            SELECT ds.seccion_code, count(*) AS vv_georreferenciadas
            FROM vv_pts p
            JOIN {secciones} g ON ST_Contains(g.geometry, p.geom)
            JOIN {dim_secciones} ds ON g.geocode = ds.geocode
            GROUP BY ds.seccion_code
        ),
        alquiler_2023 AS (
            SELECT seccion_code, alquiler_mes_med, alquiler_m2_med
            FROM {alquiler}
            WHERE year = 2023 AND tipo_vivienda = 'VC'
        ),
        renta_2023 AS (
            SELECT seccion_code, renta_neta_media_hogar
            FROM {renta}
            WHERE year = 2023
        ),
        perfil AS (
            SELECT p.seccion_code,
                p.geocode,
                ds.label AS seccion_label,
                h.distrito_label,
                p.poblacion,
                COALESCE(v.vv_georreferenciadas, 0) AS vv_georreferenciadas,
                round(1000.0 * COALESCE(v.vv_georreferenciadas, 0) / NULLIF(p.poblacion, 0), 1) AS vv_georreferenciadas_por_1000_hab,
                a.alquiler_mes_med,
                a.alquiler_m2_med,
                r.renta_neta_media_hogar,
                round(100.0 * a.alquiler_mes_med * 12 / NULLIF(r.renta_neta_media_hogar, 0), 1) AS esfuerzo_pct
            FROM {poblacion} p
            JOIN {hierarchy} h ON p.seccion_code = h.seccion_code
            JOIN {dim_secciones} ds ON p.geocode = ds.geocode
            LEFT JOIN vv_sec v ON p.seccion_code = v.seccion_code
            LEFT JOIN alquiler_2023 a ON p.seccion_code = a.seccion_code
            LEFT JOIN renta_2023 r ON p.seccion_code = r.seccion_code
        ),
        scored AS (
            SELECT seccion_code,
                round(100.0 * (
                    percent_rank() OVER (ORDER BY esfuerzo_pct)
                    + percent_rank() OVER (ORDER BY vv_georreferenciadas_por_1000_hab)
                ) / 2.0, 1) AS indice_presion
            FROM perfil
            WHERE esfuerzo_pct IS NOT NULL AND vv_georreferenciadas_por_1000_hab IS NOT NULL
        )
        SELECT p.seccion_code,
            p.seccion_label,
            p.distrito_label,
            p.poblacion,
            p.vv_georreferenciadas,
            p.vv_georreferenciadas_por_1000_hab,
            p.alquiler_mes_med,
            p.alquiler_m2_med,
            p.renta_neta_media_hogar,
            p.esfuerzo_pct,
            s.indice_presion,
            ST_AsGeoJSON(ST_SimplifyPreserveTopology(g.geometry, 0.0001)) AS geojson,
            ST_YMin(g.geometry) AS min_lat,
            ST_YMax(g.geometry) AS max_lat,
            ST_XMin(g.geometry) AS min_lon,
            ST_XMax(g.geometry) AS max_lon
        FROM perfil p
        LEFT JOIN scored s ON p.seccion_code = s.seccion_code
        JOIN {secciones} g ON p.geocode = g.geocode
        ORDER BY s.indice_presion DESC NULLS LAST, p.seccion_code
    """)


def viviendas_vacacionales_por_barrio() -> pd.DataFrame:
    vv_geocod = legacy_source("vivienda/viviendas_vacacionales_geocodificadas.parquet")
    barrios = legacy_source("geografia/barrios_lpgc.parquet")
    return query(f"""
        WITH vv_pts AS (
            SELECT establecimiento_id, ST_Point(longitud_final, latitud_final) AS geom
            FROM {vv_geocod}
            WHERE latitud_final IS NOT NULL AND longitud_final IS NOT NULL AND coord_en_gran_canaria
        ),
        barrio_counts AS (
            SELECT b.geocode AS barrio_code, count(*) AS vv_georreferenciadas
            FROM vv_pts p
            JOIN {barrios} b ON ST_Contains(b.geometry, p.geom)
            GROUP BY b.geocode
        )
        SELECT b.label AS barrio,
            b.geocode AS barrio_code,
            COALESCE(v.vv_georreferenciadas, 0) AS vv_georreferenciadas
        FROM {barrios} b
        LEFT JOIN barrio_counts v ON b.geocode = v.barrio_code
        ORDER BY vv_georreferenciadas DESC, barrio
    """)


# ── Movilidad ─────────────────────────────────────────────────────────────


def accidentes_evolucion() -> pd.DataFrame:
    return query(f"""SELECT year, accidentes, media_heridos
        FROM {_artifact("atestados-accidentes", "mart", "mart_atestados_anual.parquet")}
        ORDER BY year""")


def accidentes_franja_horaria() -> pd.DataFrame:
    return query(f"""SELECT franja, accidentes, media_heridos
        FROM {_artifact("atestados-accidentes", "mart", "mart_atestados_hora.parquet")}
        ORDER BY accidentes DESC""")


def gtfs_paradas_map() -> pd.DataFrame:
    return query(f"""SELECT stop_name, stop_lat, stop_lon
        FROM {legacy_source("movilidad/gtfs_stops.parquet")}""")


def sitycleta_stations() -> pd.DataFrame:
    return query(f"""SELECT Nombre, Calle, Latitud, Longitud
        FROM {legacy_source("movilidad/sitycleta.parquet")}""")


# ── Ambiente ─────────────────────────────────────────────────────────────


def calidad_aire_estaciones() -> pd.DataFrame:
    return query(f"""SELECT nombre_estacion AS estacion, nombre_parametro AS parametro,
        count(*) AS lecturas,
        round(avg(CAST(valor_numerico AS DOUBLE)) FILTER (WHERE valor_texto<>'No disponible'),2) AS media,
        max(datetime) AS ultima_lectura
        FROM {legacy_source("ambiente/calidad_aire_estaciones.parquet")}
        GROUP BY 1,2 ORDER BY 1,2""")


def calidad_aire_stazioni_geo() -> pd.DataFrame:
    return query(
        f"""SELECT * FROM {legacy_source("ambiente/calidad_aire_estaciones_geo.parquet")}"""
    )


def calidad_aire_gemelo() -> pd.DataFrame:
    return query(f"""SELECT mercado, label as sensor, count(*) as lecturas,
        round(avg(pm2_5),1) as pm25, round(avg(pm_10),1) as pm10,
        round(avg(co2),0) as co2, round(avg(temperatura),1) as temp
        FROM {legacy_source("ambiente/calidad_aire_gemelo.parquet")}
        GROUP BY 1,2 ORDER BY 1,2""")


# ── Geografía ─────────────────────────────────────────────────────────────


def distritos_resumen() -> pd.DataFrame:
    return query(f"""SELECT label as distrito, pact_t as activos, tpar_t as tasa_paro, tsal_t as tasa_salarizacion
        FROM {legacy_source("geografia/dim_distritos.parquet")}""")


def callejero_stats() -> pd.DataFrame:
    return query(f"""SELECT tipo_via, count(*) as vie, round(sum(longitud_m)) as lunghezza_totale
        FROM {legacy_source("geografia/callejero_lpgc.parquet")}
        GROUP BY tipo_via ORDER BY vie DESC""")
