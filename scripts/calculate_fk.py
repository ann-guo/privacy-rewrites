"""Calculate Flesch–Kincaid Grade Level for CSV text columns."""

import argparse
import csv
from pathlib import Path

import textstat


COLUMN_MAPPING = {
    "sentence": "FK_score_original_sentence",
    "human_rewrite": "FK_score_human_rewrite",
    "Rewritten - P1: plain": "FK_score_P1",
    "Rewritten - P2: condition aware": "FK_score_P2",
}


def calculate_score(text):
    """Leave empty or punctuation-only text unscored."""
    text = " ".join((text or "").split())

    if not any(character.isalpha() for character in text):
        return ""

    return round(textstat.flesch_kincaid_grade(text), 2)


def process_csv(input_path, output_dir):
    with input_path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        headers = list(reader.fieldnames or [])

        if len(headers) != len(set(headers)):
            raise ValueError(f"{input_path}: duplicate column headers")

        mapping = {
            source: target
            for source, target in COLUMN_MAPPING.items()
            if source in headers
        }

        if not mapping:
            raise ValueError(f"{input_path}: no recognized text columns")

        rows = list(reader)

    # Reuse existing score columns; append any missing ones.
    for target in mapping.values():
        if target not in headers:
            headers.append(target)

    for row in rows:
        for source, target in mapping.items():
            row[target] = calculate_score(row.get(source))

    output_path = output_dir / f"{input_path.stem}_fk_scored.csv"

    if output_path.resolve() == input_path.resolve():
        raise ValueError("Output must differ from the input file")

    output_dir.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Saved {output_path} ({len(rows)} rows)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("results"),
    )
    args = parser.parse_args()

    textstat.set_lang("en_US")

    for input_path in args.files:
        process_csv(input_path, args.output_dir)


if __name__ == "__main__":
    main()