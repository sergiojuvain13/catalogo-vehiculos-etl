import csv
import json
from pathlib import Path
from typing import Any


def read_records(path: Path) -> list[dict[str, Any]]:
    """Esto lee un archivo CSV o JSON y devuelve registros planos con estructura común."""
    if not path.exists():
        raise FileNotFoundError(f"No se encontró el archivo: {path}")

    suffix = path.suffix.lower()
    if suffix == ".csv":
        return _read_csv(path)
    if suffix == ".json":
        return _read_json(path)
    raise ValueError(f"Formato no soportado: '{suffix}'. Usa .csv o .json.")


def _read_csv(path: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for line_num, row in enumerate(reader, start=2):
            records.append({
                "source_ref": f"fila {line_num}",
                "brand": row.get("marca") or row.get("brand") or "",
                "model": row.get("modelo") or row.get("model") or "",
                "country": row.get("pais") or row.get("country") or "",
            })
    return records


def _read_json(path: Path) -> list[dict[str, Any]]:
    try:
        with path.open("r", encoding="utf-8-sig") as f:
            raw = json.load(f)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"JSON inválido en {path.name} (línea {exc.lineno}, columna {exc.colno}): {exc.msg}"
        ) from exc

    if not isinstance(raw, list):
        raise ValueError("Se esperaba una lista JSON de objetos con 'marca'/'brand' y 'modelos'/'models'.")

    records: list[dict[str, Any]] = []
    for idx, item in enumerate(raw, start=1):
        if not isinstance(item, dict):
            records.append({"source_ref": f"item {idx}", "brand": "", "model": "", "country": ""})
            continue

        brand = item.get("marca") or item.get("brand") or ""
        country = item.get("pais") or item.get("country") or ""
        models = item.get("modelos") if "modelos" in item else item.get("models")

        if models is None:
            records.append({
                "source_ref": f"item {idx}",
                "brand": brand,
                "model": item.get("modelo") or item.get("model") or "",
                "country": country,
            })
            continue

        if not isinstance(models, list) or not models:
            records.append({"source_ref": f"item {idx}", "brand": brand, "model": "", "country": country})
            continue

        for m_idx, model in enumerate(models, start=1):
            model_name = model if isinstance(model, str) else ""
            if isinstance(model, dict):
                model_name = model.get("nombre") or model.get("name") or ""
            records.append({
                "source_ref": f"item {idx}.modelos[{m_idx}]",
                "brand": brand,
                "model": model_name,
                "country": country,
            })

    return records