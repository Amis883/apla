import io
from pathlib import Path

from fastapi import HTTPException

TEXT_EXT = {".txt", ".md"}
IMAGE_EXT = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}
ALLOWED = TEXT_EXT | IMAGE_EXT.keys() | {".pdf", ".docx"}


def ext_of(filename: str) -> str:
    return Path(filename).suffix.lower()


def is_image(filename: str) -> bool:
    return ext_of(filename) in IMAGE_EXT


def image_media_type(filename: str) -> str:
    return IMAGE_EXT[ext_of(filename)]


def extract_text(filename: str, data: bytes) -> str:
    """Text from pdf/docx/txt. Images are handled separately via vision."""
    ext = ext_of(filename)
    if ext not in ALLOWED:
        raise HTTPException(415, f"Unsupported file type: {ext or 'unknown'}")
    try:
        if ext == ".pdf":
            from pypdf import PdfReader

            reader = PdfReader(io.BytesIO(data))
            return "\n".join((p.extract_text() or "") for p in reader.pages).strip()
        if ext == ".docx":
            from docx import Document

            doc = Document(io.BytesIO(data))
            parts = [p.text for p in doc.paragraphs]
            for t in doc.tables:
                for row in t.rows:
                    parts.append(" | ".join(c.text for c in row.cells))
            return "\n".join(parts).strip()
        return data.decode("utf-8", errors="ignore").strip()
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(422, f"Could not read {filename}. Is the file corrupted or password-protected?")
