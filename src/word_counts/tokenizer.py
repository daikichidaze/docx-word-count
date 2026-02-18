import re


_APOSTROPHES = {
    "\u2018": "'",
    "\u2019": "'",
    "\u02bc": "'",
}


def normalize_text(text: str) -> str:
    normalized = text.lower()
    for src, dst in _APOSTROPHES.items():
        normalized = normalized.replace(src, dst)
    normalized = normalized.replace("-", " ")
    return normalized


def tokenize_text(text: str) -> list[str]:
    normalized = normalize_text(text)
    return re.findall(r"[a-z0-9]+(?:'[a-z0-9]+)*", normalized)
