import argparse
import json
import re
import sys
from pathlib import Path

from labs.lab04.analysis import build_report, extract_record
from labs.lab04.api_client import fetch_response
from shared.student import VARIANT_NUMBER

CVE_PATTERN = re.compile(r"^CVE-[0-9]{4}-[0-9]{4,}$")


def load_response(path):
    """Завантажує JSON-відповідь із локального файлу."""
    try:
        with Path(path).open("r", encoding="utf-8") as file:
            return json.load(file)
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError(f"Не вдалося прочитати JSON-файл: {error}") from error


def validate_variant():
    """Перевіряє номер варіанта студента."""
    if (
        isinstance(VARIANT_NUMBER, bool)
        or not isinstance(VARIANT_NUMBER, int)
        or not 1 <= VARIANT_NUMBER <= 15
    ):
        raise ValueError("Номер варіанта має бути цілим числом від 1 до 15.")

    return VARIANT_NUMBER


def main(argv=None):
    parser = argparse.ArgumentParser(description="Отримання даних про CVE з NVD API.")
    parser.add_argument(
        "--cve",
        required=True,
        help="Ідентифікатор вразливості, наприклад CVE-2024-1234.",
    )
    parser.add_argument(
        "--input",
        help="Шлях до локального JSON-файлу.",
    )

    args = parser.parse_args(argv)

    if not CVE_PATTERN.fullmatch(args.cve):
        print("Помилка: неправильний формат CVE ID.", file=sys.stderr)
        return 2

    try:
        variant = validate_variant()

        if args.input:
            payload = load_response(args.input)
        else:
            payload = fetch_response(args.cve)

        record = extract_record(payload, args.cve)
        report = build_report(record, args.cve, variant)

        print(json.dumps(report, ensure_ascii=False))
        return 0

    except (ValueError, RuntimeError) as error:
        print(f"Помилка: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
