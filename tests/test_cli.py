import os
import subprocess
import sys
import zipfile
from pathlib import Path


W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def _make_docx(path: Path, files: dict[str, str]) -> None:
    with zipfile.ZipFile(path, "w") as zf:
        for name, content in files.items():
            zf.writestr(name, content)


def _xml_with_text(text: str) -> str:
    return (
        f'<w:document xmlns:w="{W_NS}"><w:body><w:p><w:r><w:t>{text}</w:t>'
        "</w:r></w:p></w:body></w:document>"
    )


def _run_cli(args: list[str], cwd: Path) -> subprocess.CompletedProcess:
    env = os.environ.copy()
    src_path = str(cwd / "src")
    env["PYTHONPATH"] = src_path if not env.get("PYTHONPATH") else f"{src_path}:{env['PYTHONPATH']}"
    return subprocess.run(
        [sys.executable, "scripts/count_words_docx.py", *args],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
    )


def test_cli_requires_input():
    repo_root = Path(__file__).resolve().parents[1]
    result = _run_cli([], repo_root)

    assert result.returncode != 0
    assert "--input" in result.stderr


def test_cli_errors_for_missing_input_file(tmp_path):
    repo_root = Path(__file__).resolve().parents[1]
    missing = tmp_path / "missing.docx"

    result = _run_cli(["--input", str(missing)], repo_root)

    assert result.returncode != 0
    assert "Input file does not exist" in result.stderr


def test_cli_errors_for_non_docx_input(tmp_path):
    repo_root = Path(__file__).resolve().parents[1]
    non_docx = tmp_path / "sample.txt"
    non_docx.write_text("text", encoding="utf-8")

    result = _run_cli(["--input", str(non_docx)], repo_root)

    assert result.returncode != 0
    assert "Input file must be a .docx file" in result.stderr


def test_cli_errors_for_invalid_include_sections(tmp_path):
    repo_root = Path(__file__).resolve().parents[1]
    docx = tmp_path / "sample.docx"
    _make_docx(docx, {"word/document.xml": _xml_with_text("Hello")})

    result = _run_cli(["--input", str(docx), "--include-sections", "document,invalid"], repo_root)

    assert result.returncode != 0
    assert "Invalid section" in result.stderr


def test_cli_generates_csv_for_valid_input(tmp_path):
    repo_root = Path(__file__).resolve().parents[1]
    docx = tmp_path / "sample.docx"
    output = tmp_path / "output.csv"
    _make_docx(
        docx,
        {
            "word/document.xml": _xml_with_text("Hello hello"),
            "word/footnotes.xml": _xml_with_text("world"),
        },
    )

    result = _run_cli(
        ["--input", str(docx), "--output", str(output), "--include-sections", "document,footnotes"],
        repo_root,
    )

    assert result.returncode == 0
    assert output.read_text(encoding="utf-8") == "word,count\nhello,2\nworld,1\n"
