from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
DATASET_CONFIGS = sorted((ROOT / "datasets").glob("*/dataset.yml"))


def test_at_least_one_dataset() -> None:
    assert DATASET_CONFIGS, "No hay datasets/*/dataset.yml"


@pytest.mark.parametrize("cfg_path", DATASET_CONFIGS, ids=lambda p: p.parent.name)
def test_dataset_contract(cfg_path: Path) -> None:
    cfg = yaml.safe_load(cfg_path.read_text())
    dataset = cfg.get("dataset") or {}
    clean = cfg.get("clean") or {}
    mart = cfg.get("mart") or {}

    assert dataset.get("name"), f"{cfg_path}: falta dataset.name"
    assert dataset.get("years"), f"{cfg_path}: falta dataset.years"
    assert cfg.get("root"), f"{cfg_path}: falta root"

    assert clean.get("sql"), f"{cfg_path}: falta clean.sql"
    assert (cfg_path.parent / clean["sql"]).exists(), f"{cfg_path}: no existe clean.sql"

    tables = mart.get("tables") or []
    assert tables, f"{cfg_path}: falta mart.tables"
    for table in tables:
        assert table.get("name"), f"{cfg_path}: mart sin name"
        assert table.get("sql"), f"{cfg_path}: mart {table.get('name')} sin sql"
        assert (cfg_path.parent / table["sql"]).exists(), f"{cfg_path}: no existe {table['sql']}"


@pytest.mark.parametrize("cfg_path", DATASET_CONFIGS, ids=lambda p: p.parent.name)
def test_clean_sql_does_not_use_select_star(cfg_path: Path) -> None:
    cfg = yaml.safe_load(cfg_path.read_text())
    sql = (cfg_path.parent / cfg["clean"]["sql"]).read_text().upper()
    assert "SELECT *" not in sql, f"{cfg_path}: clean.sql usa SELECT *"


def test_coverage_contract() -> None:
    coverage_path = ROOT / "meta" / "coverage.json"
    assert coverage_path.exists(), "falta meta/coverage.json"
    payload = json.loads(coverage_path.read_text())
    assert payload.get("schema_version") == 1
    datasets = payload.get("datasets") or {}

    slugs = {p.parent.name for p in DATASET_CONFIGS}
    assert set(datasets) == slugs, "meta/coverage.json debe cubrir exactamente datasets/"

    for cfg_path in DATASET_CONFIGS:
        slug = cfg_path.parent.name
        meta = datasets[slug]
        cfg = yaml.safe_load(cfg_path.read_text())
        config_name = (cfg.get("dataset") or {}).get("name")
        assert meta.get("name") == config_name, f"{slug}: name no coincide"
        for field in ("scope", "grain", "frequency", "latest_period", "partial_years"):
            assert field in meta, f"{slug}: falta {field}"
        assert isinstance(meta["partial_years"], list)
        assert all(isinstance(year, int) for year in meta["partial_years"])


def test_published_manifest_is_consistent() -> None:
    manifest_path = ROOT / "artifacts" / "manifest.json"
    if not manifest_path.exists():
        pytest.skip("artifacts/manifest.json no generado todavia")

    manifest = json.loads(manifest_path.read_text())
    assert manifest.get("artifacts"), "manifest sin artefactos"
    coverage = json.loads((ROOT / "meta" / "coverage.json").read_text())["datasets"]
    assert manifest.get("coverage") == coverage
    for entry in manifest["artifacts"]:
        path = ROOT / entry["file"]
        assert path.exists(), f"falta {entry['file']}"
        assert path.stat().st_size == entry["bytes"]
