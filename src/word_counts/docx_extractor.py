import logging
import zipfile
from pathlib import Path

from lxml import etree


W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
PART_PATHS = {
    "document": "word/document.xml",
    "footnotes": "word/footnotes.xml",
    "endnotes": "word/endnotes.xml",
}


def _extract_wt_text(xml_bytes: bytes) -> str:
    root = etree.fromstring(xml_bytes)
    texts = root.xpath(".//w:t/text()", namespaces={"w": W_NS})
    return " ".join(text.strip() for text in texts if text.strip())


def extract_text_from_docx(docx_path: Path, sections: tuple[str, ...]) -> str:
    chunks: list[str] = []
    with zipfile.ZipFile(docx_path) as zf:
        for section in sections:
            part_path = PART_PATHS[section]
            try:
                xml_bytes = zf.read(part_path)
            except KeyError:
                logging.warning("Missing OOXML part: %s", part_path)
                continue
            text = _extract_wt_text(xml_bytes)
            if text:
                chunks.append(text)
    return " ".join(chunks)
