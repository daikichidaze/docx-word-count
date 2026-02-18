import zipfile
from pathlib import Path

from word_counts.docx_extractor import extract_text_from_docx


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


def test_extracts_document_footnotes_and_endnotes(tmp_path):
    docx = tmp_path / "sample.docx"
    _make_docx(
        docx,
        {
            "word/document.xml": _xml_with_text("Body"),
            "word/footnotes.xml": _xml_with_text("Footnote"),
            "word/endnotes.xml": _xml_with_text("Endnote"),
        },
    )

    text = extract_text_from_docx(docx, ("document", "footnotes", "endnotes"))

    assert text == "Body Footnote Endnote"


def test_missing_requested_part_warns_and_continues(tmp_path, caplog):
    docx = tmp_path / "missing_footnotes.docx"
    _make_docx(
        docx,
        {
            "word/document.xml": _xml_with_text("Body"),
        },
    )

    text = extract_text_from_docx(docx, ("document", "footnotes"))

    assert text == "Body"
    assert "Missing OOXML part" in caplog.text
