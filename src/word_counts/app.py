import argparse
from pathlib import Path

from word_counts.counter import count_words, sort_word_counts
from word_counts.csv_writer import default_output_path, write_word_counts_csv
from word_counts.docx_extractor import PART_PATHS, extract_text_from_docx
from word_counts.tokenizer import tokenize_text


ALLOWED_SECTIONS = tuple(PART_PATHS.keys())


def parse_sections(raw: str) -> tuple[str, ...]:
    sections = tuple(part.strip() for part in raw.split(",") if part.strip())
    if not sections:
        raise ValueError("At least one section is required")
    invalid = [part for part in sections if part not in ALLOWED_SECTIONS]
    if invalid:
        raise ValueError(f"Invalid section: {invalid[0]}")
    return sections


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Count words from DOCX text sections.")
    parser.add_argument("--input", required=True, help="Input .docx path")
    parser.add_argument("--output", help="Output CSV path")
    parser.add_argument(
        "--include-sections",
        default="document,footnotes,endnotes",
        help="Comma separated sections from: document,footnotes,endnotes",
    )
    return parser


def run(input_path: Path, output_path: Path, sections: tuple[str, ...]) -> None:
    text = extract_text_from_docx(input_path, sections)
    tokens = tokenize_text(text)
    counts = count_words(tokens)
    sorted_rows = sort_word_counts(counts)
    write_word_counts_csv(sorted_rows, output_path)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    input_path = Path(args.input)
    if not input_path.exists():
        parser.error("Input file does not exist")
    if input_path.suffix.lower() != ".docx":
        parser.error("Input file must be a .docx file")

    try:
        sections = parse_sections(args.include_sections)
    except ValueError as exc:
        parser.error(str(exc))

    output_path = Path(args.output) if args.output else default_output_path(input_path)
    run(input_path, output_path, sections)
    return 0
