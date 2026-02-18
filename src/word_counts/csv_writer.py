import csv
from pathlib import Path


def default_output_path(input_path: Path) -> Path:
    return input_path.with_name(f"{input_path.stem}_word_counts.csv")


def write_word_counts_csv(rows: list[tuple[str, int]], output_path: Path) -> None:
    with output_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["word", "count"])
        writer.writerows(rows)
