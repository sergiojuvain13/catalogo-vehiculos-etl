import html
import re
import unicodedata
from typing import Any


def clean_text(value: Any) -> tuple[str, bool]:
    """Limpia espacios y decodifica entidades HTML."""
    if value is None:
        return "", False
    raw_str = str(value)
    unescaped = html.unescape(raw_str)
    html_fixed = unescaped != raw_str
    cleaned = re.sub(r"\s+", " ", unescaped).strip()
    return cleaned, html_fixed


def slugify(text: str) -> str:
    """Genera un identificador ASCII seguro"""
    normalized = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "_", normalized.lower()).strip("_")


def clean_and_validate(
    raw_records: list[dict[str, Any]],
) -> tuple[list[dict[str, str]], list[dict[str, str]], list[dict[str, str]]]:
    """Normaliza, valida y deduplica registros."""
    valid_records: list[dict[str, str]] = []
    issues: list[dict[str, str]] = []
    fixes: list[dict[str, str]] = []
    seen_pairs: set[tuple[str, str]] = set()

    for rec in raw_records:
        ref = str(rec.get("source_ref", "?"))
        brand, brand_html_fixed = clean_text(rec.get("brand"))
        model, model_html_fixed = clean_text(rec.get("model"))
        country, country_html_fixed = clean_text(rec.get("country"))

        if not brand:
            issues.append({"ref": ref, "reason": "marca_vacia", "raw": str(rec)})
            continue

        if not model:
            issues.append({"ref": ref, "reason": "modelo_vacio", "raw": str(rec)})
            continue

        brand_slug = slugify(brand)
        model_slug = slugify(model)

        if not brand_slug:
            issues.append({"ref": ref, "reason": "marca_invalida", "raw": brand})
            continue

        if not model_slug:
            issues.append({"ref": ref, "reason": "modelo_invalido", "raw": model})
            continue

        if brand_html_fixed:
            fixes.append({"ref": ref, "field": "brand", "before": str(rec.get("brand")), "after": brand})
        if model_html_fixed:
            fixes.append({"ref": ref, "field": "model", "before": str(rec.get("model")), "after": model})
        if country_html_fixed:
            fixes.append({"ref": ref, "field": "country", "before": str(rec.get("country")), "after": country})

        key = (brand_slug, model_slug)
        if key in seen_pairs:
            issues.append({"ref": ref, "reason": "duplicado", "raw": f"{brand} - {model}"})
            continue

        seen_pairs.add(key)
        valid_records.append({
            "brand": brand,
            "brand_slug": brand_slug,
            "model": model,
            "model_slug": model_slug,
            "country": country,
        })

    valid_records.sort(key=lambda x: (x["brand_slug"], x["model_slug"]))
    return valid_records, issues, fixes