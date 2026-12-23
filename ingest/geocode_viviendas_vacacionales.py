"""Geocodifica las viviendas vacacionales sin coordenadas con CartoCiudad (IGN).

Lee el CLEAN publicado de `registro-viviendas-vacacionales`, reutiliza las
coordenadas del registro cuando existen y geocodifica los registros sin
coordenadas usando la dirección + municipio. El resultado es un parquet
legacy en `parquet/vivienda/viviendas_vacacionales_geocodificadas.parquet`
con una fila por establecimiento (incluye el estado del intento).

Uso:
    python ingest/geocode_viviendas_vacacionales.py
    python ingest/geocode_viviendas_vacacionales.py --retry-failed
    python ingest/geocode_viviendas_vacacionales.py --delay 0.12
"""
from __future__ import annotations

import argparse
import concurrent.futures
import glob
import json
import os
import re
import sys
import time
from pathlib import Path
from urllib.parse import quote

import duckdb
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import http_utils
from http_utils import fetch_text

BASE = Path(__file__).resolve().parents[1]
CLEAN_GLOB = str(
    BASE / "artifacts" / "clean" / "registro-viviendas-vacacionales" / "*"
    / "viviendas_vacacionales_registro_*_clean.parquet"
)
OUT = BASE / "parquet" / "vivienda" / "viviendas_vacacionales_geocodificadas.parquet"
API_URL = "https://www.cartociudad.es/geocoder/api/geocoder/candidatesJsonp"
MUNI_CODE = "35016"
PROVINCE_CODE = "35"

NOISE_RE = re.compile(
    r"(?i)\b(?:escalera|esc|planta|pl\.?|piso|pta\.?|puerta|pt\.?|bajo|bj|"
    r"izq\.?|izqda\.?|dcha\.?|der\.?|centro|interior|int\.?|atico|ático|"
    r"local|bloque|portal|p\.\s*\d)\b.*$"
)
TYPES_RE = re.compile(
    r"(?i)^(calle|avenida|avda\.?|paseo|plaza|plaza|plta\.?|camino|carrera|"
    r"ronda|travesia|travesía|callejón|callejon|urbanización|urbanizacion|"
    r"polígono|poligono|barrio|parque|carretera|ctra\.?)\b"
)


def clean_address(value: object) -> str:
    text = str(value or "").strip()
    text = re.sub(
        r"(?i)\b(las palmas de gran canaria|las palmas|gran canaria)\b",
        " ",
        text,
    )
    text = re.sub(r"\b35\d{3}\b", " ", text)
    text = re.sub(r"(?i)\b(cl|c/)\s*", "Calle ", text)
    text = re.sub(r"(?i)\bdr\.?\s+", "Doctor ", text)
    text = re.sub(r"(?i)\bctra\.?\s*", "Carretera ", text)
    text = re.sub(r"\s+", " ", text).strip(" ,.-")
    return text


def extract_street_number(text: str) -> tuple[str, str | None]:
    base = NOISE_RE.sub("", text).strip(" ,.-")
    match = re.match(
        r"^(.*?)[,\s]+(\d+[A-Za-z]?(?:\s*[-–]\s*\d+[A-Za-z]?)?)(?:\b.*)?$",
        base,
    )
    if not match:
        return base, None
    street = match.group(1).strip(" ,.-")
    raw_num = re.sub(r"[-–].*$", "", match.group(2)).strip()
    digits = re.sub(r"\D", "", raw_num)
    number = str(int(digits)) if digits else raw_num
    return street, number


def query_variants(address: object) -> list[str]:
    cleaned = clean_address(address)
    street, number = extract_street_number(cleaned)
    street = street.strip(" ,.-")
    if not street:
        return [cleaned] if cleaned else []

    variants: list[str] = []

    def add(value: str | None) -> None:
        value = (value or "").strip(" ,.-")
        if value and value not in variants:
            variants.append(value)

    if number:
        add(f"{street} {number}")
    if street and not TYPES_RE.match(street):
        with_prefix = f"Calle {street}"
        if number:
            add(f"{with_prefix} {number}")
        add(with_prefix)
    add(cleaned)
    add(street)
    return variants


def parse_jsonp(text: str):
    text = text.strip()
    if text.startswith("callback("):
        text = text[len("callback("):].rstrip(";)")
    try:
        payload = json.loads(text)
    except ValueError:
        return []
    return payload if isinstance(payload, list) else []


def fetch_candidates(query: str) -> list[dict]:
    url = f"{API_URL}?q={quote(query)}"
    try:
        text = fetch_text(url, encoding="utf-8", max_retries=3, delay=2)
    except (OSError, RuntimeError, ValueError) as exc:  # pragma: no cover - network/runtime
        print(f"    WARN geocoder error: {exc}")
        return []
    return parse_jsonp(text)


def pick_candidate(
    candidates: list[dict], number: str | None, postal_code: object
) -> tuple[dict | None, str | None]:
    lp = [
        c for c in candidates
        if str(c.get("muniCode")) == MUNI_CODE
        and str(c.get("provinceCode")) == PROVINCE_CODE
        and c.get("lat") not in (None, 0, "0")
        and c.get("lng") not in (None, 0, "0")
    ]
    if not lp:
        return None, None
    cp = str(postal_code or "").strip()
    if cp:
        cp_matches = [c for c in lp if str(c.get("postalCode")) == cp]
        if cp_matches:
            lp = cp_matches

    if number:
        exact = [
            c for c in lp
            if str(c.get("type", "")).lower() == "portal"
            and str(c.get("portalNumber")) == number
        ]
        if exact:
            return exact[0], "portal_exacto"

    portals = [c for c in lp if str(c.get("type", "")).lower() == "portal"]
    if portals:
        return portals[0], "portal_aproximado"

    return lp[0], "calle"


def geocode_one(address: object, postal_code: object) -> dict:
    variants = query_variants(address)
    for variant in variants:
        query = f"{variant}, Las Palmas de Gran Canaria"
        candidates = fetch_candidates(query)
        _, number = extract_street_number(clean_address(address))
        candidate, precision = pick_candidate(candidates, number, postal_code)
        if not candidate:
            continue
        lat = float(candidate.get("lat"))
        lng = float(candidate.get("lng"))
        return {
            "latitud_geocod": lat,
            "longitud_geocod": lng,
            "precision_geocod": precision,
            "metodo_geocod": "cartociudad",
            "query_geocod": query,
            "address_geocod": candidate.get("address"),
            "postal_code_geocod": str(candidate.get("postalCode") or "") or None,
            "muni_code_geocod": str(candidate.get("muniCode") or "") or None,
            "geocod_attempted": True,
        }
    last_query = f"{variants[-1]}, Las Palmas de Gran Canaria" if variants else None
    return {
        "latitud_geocod": None,
        "longitud_geocod": None,
        "precision_geocod": "sin_resultado",
        "metodo_geocod": "cartociudad",
        "query_geocod": last_query,
        "address_geocod": None,
        "postal_code_geocod": None,
        "muni_code_geocod": None,
        "geocod_attempted": True,
    }


def in_gran_canaria(lat: object, lon: object) -> bool:
    try:
        lat_f = float(lat)
        lon_f = float(lon)
    except (TypeError, ValueError):
        return False
    return 27.6 <= lat_f <= 28.3 and -16.0 <= lon_f <= -15.2


def latest_clean_file() -> Path:
    files = [Path(p) for p in glob.glob(CLEAN_GLOB)]
    if not files:
        raise FileNotFoundError(f"No hay CLEAN de registro VV: {CLEAN_GLOB}")
    return max(files, key=lambda p: (p.parent.name, p.name))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--delay", type=float, default=0.08, help="Segundos entre peticiones")
    parser.add_argument("--workers", type=int, default=4, help="Peticiones en paralelo")
    parser.add_argument("--retry-failed", action="store_true", help="Reintentar sin_resultado")
    parser.add_argument("--clean", type=Path, default=None, help="Parquet CLEAN de entrada")
    args = parser.parse_args()

    http_utils.THROTTLE = 0.0
    clean_path = args.clean or latest_clean_file()
    print(f"=== Geocode VV — CLEAN: {clean_path} ===")
    con = duckdb.connect()
    rows = con.execute(
        f"""
        SELECT establecimiento_id, direccion, codigo_postal,
               latitud, longitud, tiene_coordenadas, coord_en_gran_canaria
        FROM read_parquet('{clean_path.as_posix()}')
        ORDER BY establecimiento_id
        """
    ).fetchdf()
    con.close()
    print(f"  filas CLEAN: {len(rows)}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    old = pd.read_parquet(OUT) if OUT.exists() else pd.DataFrame()
    old_by_id = old.set_index("establecimiento_id").to_dict("index") if not old.empty else {}
    out_rows: dict[str, dict] = {}

    # Reutilizar geocodificaciones previas por ID si la dirección no cambió.
    for _, row in rows.iterrows():
        eid = row["establecimiento_id"]
        prev = old_by_id.get(eid)
        has_coords = bool(row["tiene_coordenadas"])
        row_out = {
            "establecimiento_id": eid,
            "direccion": row["direccion"],
            "codigo_postal": row["codigo_postal"],
            "latitud_final": None,
            "longitud_final": None,
            "origen_coordenada": "sin_coordenada",
            "coord_en_gran_canaria": False,
            "latitud_geocod": None,
            "longitud_geocod": None,
            "precision_geocod": None,
            "metodo_geocod": None,
            "query_geocod": None,
            "address_geocod": None,
            "postal_code_geocod": None,
            "muni_code_geocod": None,
            "geocod_attempted": False,
        }
        if has_coords and row["latitud"] is not None and row["longitud"] is not None:
            row_out.update({
                "latitud_final": float(row["latitud"]),
                "longitud_final": float(row["longitud"]),
                "origen_coordenada": "registro",
                "coord_en_gran_canaria": bool(row["coord_en_gran_canaria"]),
                "precision_geocod": "registro",
                "metodo_geocod": "registro",
                "geocod_attempted": True,
            })
        elif prev and str(prev.get("direccion") or "") == str(row["direccion"] or "") \
                and str(prev.get("codigo_postal") or "") == str(row["codigo_postal"] or ""):
            if prev.get("precision_geocod") == "sin_resultado" and args.retry_failed:
                prev = None
            if prev is not None:
                row_out.update({
                    "latitud_final": prev.get("latitud_final"),
                    "longitud_final": prev.get("longitud_final"),
                    "origen_coordenada": prev.get("origen_coordenada") or "sin_coordenada",
                    "coord_en_gran_canaria": in_gran_canaria(prev.get("latitud_final"), prev.get("longitud_final")),
                    "latitud_geocod": prev.get("latitud_geocod"),
                    "longitud_geocod": prev.get("longitud_geocod"),
                    "precision_geocod": prev.get("precision_geocod"),
                    "metodo_geocod": prev.get("metodo_geocod"),
                    "query_geocod": prev.get("query_geocod"),
                    "address_geocod": prev.get("address_geocod"),
                    "postal_code_geocod": prev.get("postal_code_geocod"),
                    "muni_code_geocod": prev.get("muni_code_geocod"),
                    "geocod_attempted": bool(prev.get("geocod_attempted", True)),
                })
        out_rows[eid] = row_out

    # Geocodificar solo los que faltan, cacheando por dirección + CP dentro de la sesión.
    session_cache: dict[tuple[str, str], dict] = {}
    for item in old_by_id.values():
        if (
            item.get("origen_coordenada") == "geocodificada"
            and item.get("latitud_geocod") is not None
            and item.get("longitud_geocod") is not None
        ):
            key = (str(item.get("direccion") or ""), str(item.get("codigo_postal") or ""))
            session_cache[key] = {
                "latitud_geocod": item.get("latitud_geocod"),
                "longitud_geocod": item.get("longitud_geocod"),
                "precision_geocod": item.get("precision_geocod"),
                "metodo_geocod": item.get("metodo_geocod"),
                "query_geocod": item.get("query_geocod"),
                "address_geocod": item.get("address_geocod"),
                "postal_code_geocod": item.get("postal_code_geocod"),
                "muni_code_geocod": item.get("muni_code_geocod"),
                "geocod_attempted": True,
            }

    pending = [
        eid for eid, row in out_rows.items()
        if not row["geocod_attempted"] and row["direccion"]
    ]
    print(f"  pendientes de geocodificar: {len(pending)}")

    def apply_result(row: dict, result: dict) -> None:
        if result.get("latitud_geocod") is not None and result.get("longitud_geocod") is not None:
            row.update({
                "latitud_final": result["latitud_geocod"],
                "longitud_final": result["longitud_geocod"],
                "origen_coordenada": "geocodificada",
                "coord_en_gran_canaria": in_gran_canaria(
                    result["latitud_geocod"], result["longitud_geocod"]
                ),
            })
        else:
            row.update({
                "latitud_final": None,
                "longitud_final": None,
                "origen_coordenada": "sin_coordenada",
                "coord_en_gran_canaria": False,
            })
        row.update({
            "latitud_geocod": result.get("latitud_geocod"),
            "longitud_geocod": result.get("longitud_geocod"),
            "precision_geocod": result.get("precision_geocod"),
            "metodo_geocod": result.get("metodo_geocod"),
            "query_geocod": result.get("query_geocod"),
            "address_geocod": result.get("address_geocod"),
            "postal_code_geocod": result.get("postal_code_geocod"),
            "muni_code_geocod": result.get("muni_code_geocod"),
            "geocod_attempted": True,
        })

    pending_by_key: dict[tuple[str, str], list[str]] = {}
    for eid in pending:
        row = out_rows[eid]
        key = (str(row["direccion"] or ""), str(row["codigo_postal"] or ""))
        pending_by_key.setdefault(key, []).append(eid)

    # Aplicar primero lo que ya está en caché (resultados previos o de la sesión).
    missing_keys: list[tuple[str, str]] = []
    for key, eids in pending_by_key.items():
        cached = session_cache.get(key)
        if cached is not None:
            for eid in eids:
                apply_result(out_rows[eid], cached)
        else:
            missing_keys.append(key)

    print(
        f"  direcciones únicas pendientes: {len(missing_keys)} "
        f"(en caché: {len(pending_by_key) - len(missing_keys)})"
    )

    def task(key: tuple[str, str]) -> tuple[tuple[str, str], dict]:
        if args.delay > 0:
            time.sleep(args.delay)
        result = geocode_one(key[0], key[1])
        return key, result

    completed_keys = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futures = [pool.submit(task, key) for key in missing_keys]
        for future in concurrent.futures.as_completed(futures):
            key, result = future.result()
            session_cache[key] = result
            for eid in pending_by_key[key]:
                apply_result(out_rows[eid], result)
            completed_keys += 1
            if completed_keys % 100 == 0:
                pd.DataFrame(list(out_rows.values())).to_parquet(OUT, index=False)
                print(
                    f"    progreso: {completed_keys}/{len(missing_keys)} direcciones",
                    flush=True,
                )

    result_df = pd.DataFrame(list(out_rows.values()))
    result_df.to_parquet(OUT, index=False)
    print(f"  -> {OUT} ({len(result_df)} filas)", flush=True)
    print(result_df["precision_geocod"].value_counts(dropna=False).to_string())
    print(f"  coord_en_gran_canaria: {int(result_df['coord_en_gran_canaria'].sum())}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
