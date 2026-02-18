## Word Counts from DOCX

This project extracts text from a `.docx` file and generates a CSV of word frequencies.

### Features
- Reads text from:
  - `word/document.xml`
  - `word/footnotes.xml`
  - `word/endnotes.xml`
- Normalizes text with the following rules:
  - lowercase conversion
  - punctuation removal
  - apostrophe preservation (for example, `don't`)
  - hyphen split (for example, `state-of-the-art` -> `state`, `of`, `the`, `art`)
- Outputs CSV in `word,count` format
- Sorts by:
  - count descending
  - word ascending (for ties)

### Setup
```bash
uv sync
```

### Run
```bash
uv run python scripts/count_words_docx.py --input "<path-to-docx>"
```

Optional arguments:
```bash
--output "<path-to-output-csv>"
--include-sections "document,footnotes,endnotes"
```

### Test
```bash
uv run pytest -q
```
