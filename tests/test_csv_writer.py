from pathlib import Path

from word_counts.csv_writer import default_output_path, write_word_counts_csv


def test_write_csv_with_header_and_rows(tmp_path):
    output = tmp_path / "out.csv"
    rows = [("apple", 3), ("banana", 2)]

    write_word_counts_csv(rows, output)

    assert output.read_text(encoding="utf-8") == "word,count\napple,3\nbanana,2\n"


def test_default_output_path_from_input_name(tmp_path):
    input_path = tmp_path / "sample.docx"
    output_path = default_output_path(input_path)

    assert output_path == tmp_path / "sample_word_counts.csv"
