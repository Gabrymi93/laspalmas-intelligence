#!/usr/bin/env python3
"""Publica los outputs del toolkit como artefactos versionados.

El estandar del Lab mantiene `out/` fuera de git. En este repo personal se
publica deliberadamente solo `clean` + `mart` en `artifacts/`, con un manifest
que permite verificar integridad y procedencia.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

import duckdb
import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out" / "data"
ARTIFACTS = ROOT / "artifacts"
MANIFEST = ARTIFACTS / "manifest.json"
COVERAGE = ROOT / "meta" / "coverage.json"


def git_commit() -> str | None:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, text=True
        ).strip()
    except (OSError, subprocess.SubprocessError):
        return None


def git_dirty() -> bool | None:
    """True se il sorgente (fuori da artifacts/) ha modifiche non committate."""
    try:
        status = subprocess.check_output(
            ["git", "status", "--porcelain", "--", ".", ":(exclude)artifacts"],
            cwd=ROOT,
            text=True,
        ).strip()
        return bool(status)
    except (OSError, subprocess.SubprocessError):
        return None


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def dataset_configs() -> list[tuple[str, dict]]:
    configs = []
    for cfg_path in sorted((ROOT / "datasets").glob("*/dataset.yml")):
        configs.append((cfg_path.parent.name, yaml.safe_load(cfg_path.read_text())))
    return configs


def load_coverage() -> dict[str, dict]:
    if not COVERAGE.exists():
        raise FileNotFoundError(f"No existe {COVERAGE}")
    payload = json.loads(COVERAGE.read_text())
    datasets = payload.get("datasets")
    if not isinstance(datasets, dict):
        raise TypeError("meta/coverage.json: falta el objeto datasets")
    return datasets


def cleanup_orphan_dirs(known_slugs: set[str]) -> None:
    for layer in ("clean", "mart"):
        layer_root = ARTIFACTS / layer
        if not layer_root.exists():
            continue
        for child in layer_root.iterdir():
            if child.is_dir() and child.name not in known_slugs:
                shutil.rmtree(child)


def layer_files(name: str, layer: str, years: list[object] | None) -> list[Path]:
    layer_dir = OUT / layer / name
    if not layer_dir.exists():
        return []
    allowed_years = {str(y) for y in (years or [])}
    files = [
        p
        for p in layer_dir.rglob("*.parquet")
        if "_run" not in p.parts and (not allowed_years or p.parent.name in allowed_years)
    ]
    return sorted(files)


def publish() -> int:
    if not OUT.exists():
        print(f"ERROR: no existe {OUT}. Ejecuta antes el toolkit.", file=sys.stderr)
        return 1

    configs = dataset_configs()
    known_slugs = {slug for slug, _ in configs}
    try:
        coverage = load_coverage()
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    if set(coverage) != known_slugs:
        missing = sorted(known_slugs - set(coverage))
        extra = sorted(set(coverage) - known_slugs)
        print(
            "ERROR: meta/coverage.json no coincide con datasets/ "
            f"(missing={missing}, extra={extra})",
            file=sys.stderr,
        )
        return 1

    missing_outputs = []
    for slug, cfg in configs:
        name = (cfg.get("dataset") or {}).get("name")
        if not name:
            continue
        years = (cfg.get("dataset") or {}).get("years")
        for layer in ("clean", "mart"):
            if not layer_files(name, layer, years):
                missing_outputs.append(f"{slug}/{layer}")
    if missing_outputs:
        print(
            "ERROR: faltan outputs en out/ para: "
            f"{', '.join(missing_outputs)}. Ejecuta antes el toolkit.",
            file=sys.stderr,
        )
        return 1

    cleanup_orphan_dirs(known_slugs)
    con = duckdb.connect()
    entries = []
    published = 0

    for slug, cfg in configs:
        name = (cfg.get("dataset") or {}).get("name")
        if not name:
            print(f"WARN: {slug} sin dataset.name, se omite", file=sys.stderr)
            continue

        years = (cfg.get("dataset") or {}).get("years")
        for layer in ("clean", "mart"):
            files = layer_files(name, layer, years)
            target_root = ARTIFACTS / layer / slug
            if not files:
                if target_root.exists():
                    shutil.rmtree(target_root)
                continue

            if target_root.exists():
                shutil.rmtree(target_root)
            target_root.mkdir(parents=True, exist_ok=True)

            for src in files:
                rel = src.relative_to(OUT)
                dest = ARTIFACTS / layer / slug / rel.relative_to(Path(layer) / name)
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dest)

                rows = con.execute(
                    f"SELECT count(*) FROM read_parquet('{src.as_posix()}')"
                ).fetchone()[0]
                columns = [
                    r[0]
                    for r in con.execute(
                        f"DESCRIBE SELECT * FROM read_parquet('{src.as_posix()}')"
                    ).fetchall()
                ]
                entries.append(
                    {
                        "dataset": slug,
                        "name": name,
                        "layer": layer,
                        "year": src.parent.name,
                        "file": dest.relative_to(ROOT).as_posix(),
                        "source_file": rel.as_posix(),
                        "rows": rows,
                        "columns": columns,
                        "bytes": dest.stat().st_size,
                        "sha256": sha256(dest),
                    }
                )
                published += 1

    con.close()

    manifest = {
        "generated_at": datetime.now(UTC).isoformat(),
        "git_commit": git_commit(),
        "git_dirty": git_dirty(),
        "coverage": coverage,
        "artifacts": sorted(entries, key=lambda e: (e["dataset"], e["layer"], e["file"])),
    }
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")

    print(f"Publicados {published} parquet de {len({e['dataset'] for e in entries})} dataset.")
    print(f"Manifest: {MANIFEST.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(publish())
