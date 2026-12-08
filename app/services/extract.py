import io

import fitz  # PyMuPDF
from docx import Document


def extract_pdf(data: bytes):
    """Return [(page_number, text)] for each page that has text."""
    pages = []
    with fitz.open(stream=data, filetype="pdf") as pdf:
        for i, page in enumerate(pdf, start=1):
            text = page.get_text().strip()
            if text:
                pages.append((i, text))
    return pages


def extract_docx(data: bytes):
    """Word files have no fixed pages, so everything is returned as page 0."""
    doc = Document(io.BytesIO(data))
    parts = [p.text for p in doc.paragraphs if p.text.strip()]
    for table in doc.tables:
        for row in table.rows:
            parts.append(" | ".join(cell.text.strip() for cell in row.cells))
    text = "\n".join(parts).strip()
    return [(0, text)] if text else []


def extract_text(data: bytes, ext: str):
    return extract_pdf(data) if ext == ".pdf" else extract_docx(data)