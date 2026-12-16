"""Risoluzione delle fonti dati della dashboard.

I dataset migrati leggono da `artifacts/` (clean/mart + manifest); i dataset
ancora legacy leggono esplicitamente da `parquet/`. Il manifest è la source of
truth per i path degli artifact e per la copertura (`coverage`).
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
MANIFEST_PATH = PROJECT_ROOT / "artifacts" / "manifest.json"


@lru_cache(maxsize=1)
def manifest() -> dict:
    if not MANIFEST_PATH.exists():
        return {}
    return json.loads(MANIFEST_PATH.read_text())


def coverage() -> dict[str, dict]:
    return manifest().get("coverage", {})


def latest_period(slug: str) -> str | None:
    return (coverage().get(slug) or {}).get("latest_period")


def partial_years(slug: str) -> list[int]:
    return list((coverage().get(slug) or {}).get("partial_years", []))


def _sql_path(path: Path) -> str:
    return path.as_posix().replace("'", "''")


def artifact_path(slug: str, layer: str, filename: str) -> Path:
    matches = [
        PROJECT_ROOT / entry["file"]
        for entry in manifest().get("artifacts", [])
        if entry.get("dataset") == slug
        and entry.get("layer") == layer
        and Path(entry.get("file", "")).name == filename
    ]
    if not matches:
        raise FileNotFoundError(f"Artifact non trovato: {slug}/{layer}/{filename}")
    return matches[0]


def artifact_source(slug: str, layer: str, filename: str) -> str:
    return f"read_parquet('{_sql_path(artifact_path(slug, layer, filename))}')"


def legacy_source(relative_path: str) -> str:
    path = PROJECT_ROOT / "parquet" / relative_path
    if not path.exists():
        raise FileNotFoundError(f"Parquet legacy non trovato: {path}")
    return f"read_parquet('{_sql_path(path)}')"
