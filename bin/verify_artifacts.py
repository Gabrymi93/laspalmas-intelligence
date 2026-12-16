#!/usr/bin/env python3
"""Verifica que los artefactos publicados coincidan con el manifest."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = ROOT / "artifacts"
MANIFEST = ARTIFACTS / "manifest.json"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def verify() -> int:
    if not MANIFEST.exists():
        print(f"ERROR: no existe {MANIFEST}", file=sys.stderr)
        return 1

    manifest = json.loads(MANIFEST.read_text())
    con = duckdb.connect()
    errors = 0
    manifest_files = {ROOT / entry["file"] for entry in manifest.get("artifacts", [])}
    actual_files = {path for path in ARTIFACTS.rglob("*") if path.is_file() and path != MANIFEST}
    for extra in sorted(actual_files - manifest_files):
        print(f"ERROR: archivo extra en artifacts/: {extra.relative_to(ROOT)}", file=sys.stderr)
        errors += 1

    for entry in manifest.get("artifacts", []):
        path = ROOT / entry["file"]
        if not path.exists():
            print(f"ERROR: falta {entry['file']}", file=sys.stderr)
            errors += 1
            continue
        if sha256(path) != entry["sha256"]:
            print(f"ERROR: sha256 distinto en {entry['file']}", file=sys.stderr)
            errors += 1
            continue
        rows = con.execute(f"SELECT count(*) FROM read_parquet('{path.as_posix()}')").fetchone()[0]
        if rows != entry["rows"]:
            print(
                f"ERROR: filas {rows} != {entry['rows']} en {entry['file']}",
                file=sys.stderr,
            )
            errors += 1
            continue
        print(f"OK {entry['file']} ({rows} filas)")

    con.close()
    if errors:
        print(f"\n{errors} errores", file=sys.stderr)
        return 1
    print(f"\n{len(manifest.get('artifacts', []))} artefactos verificados.")
    return 0


if __name__ == "__main__":
    raise SystemExit(verify())
