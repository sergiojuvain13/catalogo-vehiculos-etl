import argparse
import sys
from pathlib import Path

from .cleaner import clean_and_validate
from .readers import read_records
from .writers import write_csv, write_json, write_odoo_brands_xml


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Limpia, valida y exporta catálogos de vehículos a CSV, JSON y XML de Odoo."
    )
    parser.add_argument(
        "-i",
        "--input",
        type=Path,
        required=True,
        help="Ruta del archivo de entrada (.csv o .json).",
    )
    parser.add_argument(
        "-o",
        "--out",
        type=Path,
        default=Path("data/output"),
        help="Carpeta donde se guardarán los archivos generados.",
    )
    parser.add_argument(
        "--odoo-model",
        type=str,
        default="concesionario.brand",
        help="Nombre técnico del modelo de marcas en Odoo.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    try:
        raw_records = read_records(args.input)
    except (FileNotFoundError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    valid_records, issues, fixes = clean_and_validate(raw_records)

    csv_path = args.out / "clean_catalog.csv"
    json_path = args.out / "clean_catalog.json"
    xml_path = args.out / "concesionario_data.xml"
    report_path = args.out / "report.json"

    write_csv(valid_records, csv_path)
    write_json(valid_records, json_path)
    unique_brands = write_odoo_brands_xml(valid_records, xml_path, model_name=args.odoo_model)

    report = {
        "input_file": str(args.input),
        "total_read": len(raw_records),
        "valid_records": len(valid_records),
        "unique_brands": unique_brands,
        "discarded_count": len(issues),
        "html_fixes_count": len(fixes),
        "issues": issues,
        "fixes": fixes,
    }
    write_json(report, report_path)

    print("=== Resumen ETL ===")
    print(f"Entrada:     {args.input}")
    print(f"Leidos:      {len(raw_records)}")
    print(f"Validos:     {len(valid_records)}")
    print(f"Marcas:      {unique_brands}")
    print(f"Descartados: {len(issues)}")
    print(f"Corregidos:  {len(fixes)}")
    print("\nArchivos generados:")
    print(f"- {csv_path}")
    print(f"- {json_path}")
    print(f"- {xml_path}")
    print(f"- {report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())