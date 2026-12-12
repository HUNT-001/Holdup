"""Turn an uploaded file into plain text."""

from __future__ import annotations

import io
from html.parser import HTMLParser
from pathlib import PurePath

TYPES = ["pdf", "docx", "pptx", "xlsx", "csv", "md", "txt", "html"]


class DocumentError(ValueError):
    pass


class _Visible(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        self.hidden = 0

    def handle_starttag(self, tag, attrs):
        self.hidden += tag in ("script", "style")

    def handle_endtag(self, tag):
        self.hidden -= tag in ("script", "style") and self.hidden > 0

    def handle_data(self, data):
        if not self.hidden and data.strip():
            self.parts.append(data.strip())


def _decode(data: bytes) -> str:
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return data.decode("cp1252", errors="replace")


def _pdf(data: bytes) -> str:
    import pymupdf

    with pymupdf.open(stream=data, filetype="pdf") as pdf:
        return "\n".join(page.get_text() for page in pdf)


def _docx(data: bytes) -> str:
    from docx import Document

    doc = Document(io.BytesIO(data))
    rows = [" | ".join(c.text for c in row.cells) for table in doc.tables for row in table.rows]
    return "\n".join([p.text for p in doc.paragraphs] + rows)


def _pptx(data: bytes) -> str:
    from pptx import Presentation

    lines: list[str] = []

    def walk(shapes):
        for shape in shapes:
            if hasattr(shape, "shapes"):  # grouped shapes
                walk(shape.shapes)
            elif shape.has_text_frame:
                lines.append(shape.text_frame.text)
            elif getattr(shape, "has_table", False):
                lines.extend(" | ".join(c.text for c in row.cells) for row in shape.table.rows)

    for slide in Presentation(io.BytesIO(data)).slides:
        walk(slide.shapes)
    return "\n".join(lines)


def _xlsx(data: bytes) -> str:
    from openpyxl import load_workbook

    book = load_workbook(io.BytesIO(data), read_only=True, data_only=True)
    lines = []
    for sheet in book.worksheets:
        lines.append(f"Sheet: {sheet.title}")
        for row in sheet.iter_rows(values_only=True):
            if any(cell is not None for cell in row):
                lines.append(" | ".join("" if cell is None else str(cell) for cell in row))
    book.close()
    return "\n".join(lines)


def _html(data: bytes) -> str:
    parser = _Visible()
    parser.feed(_decode(data))
    return "\n".join(parser.parts)


READERS = {"pdf": _pdf, "docx": _docx, "pptx": _pptx, "xlsx": _xlsx, "html": _html,
           "csv": _decode, "md": _decode, "txt": _decode}


def read_document(name: str, data: bytes) -> str:
    kind = PurePath(name).suffix.lower().lstrip(".")
    if kind not in READERS:
        raise DocumentError(f"Unsupported file type: {name}")
    try:
        text = READERS[kind](data).strip()
    except Exception as exc:  # parser libraries raise many unrelated types
        raise DocumentError(f"Could not read {name}: {exc}") from exc
    if not text:
        raise DocumentError(f"No text found in {name}. Scanned images are not supported.")
    return text
