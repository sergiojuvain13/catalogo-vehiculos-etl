import csv
import json
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any


def write_csv(records: list[dict[str, str]], path: Path) -> None:
    """Exporta los registros limpios a CSV en UTF-8."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = ["brand", "brand_slug", "model", "model_slug", "country"]
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)


def write_json(data: Any, path: Path) -> None:
    """Exporta datos estructurados a JSON legible en UTF-8."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def write_odoo_brands_xml(
    records: list[dict[str, str]],
    path: Path,
    model_name: str = "concesionario.brand",
) -> int:
    """Genera un XML de marcas únicas listo para Odoo."""
    path.parent.mkdir(parents=True, exist_ok=True)
    unique_brands: dict[str, dict[str, str]] = {}

    for rec in records:
        slug = rec["brand_slug"]
        if slug not in unique_brands:
            unique_brands[slug] = rec.copy()
        elif not unique_brands[slug]["country"] and rec["country"]:
            unique_brands[slug]["country"] = rec["country"]

    root = ET.Element("odoo")
    data_node = ET.SubElement(root, "data", {"noupdate": "1"})

    for slug, rec in sorted(unique_brands.items()):
        record_node = ET.SubElement(
            data_node,
            "record",
            {"id": f"brand_{slug}", "model": model_name},
        )
        name_field = ET.SubElement(record_node, "field", {"name": "name"})
        name_field.text = rec["brand"]

        if rec.get("country"):
            country_field = ET.SubElement(record_node, "field", {"name": "country"})
            country_field.text = rec["country"]

    tree = ET.ElementTree(root)
    ET.indent(tree, space="    ", level=0)
    tree.write(path, encoding="utf-8", xml_declaration=True)
    return len(unique_brands)