"""Leitura local de materiais de estudo enviados pelo usuário."""
from __future__ import annotations

from io import BytesIO
from pathlib import Path

import fitz
from docx import Document

MAX_TEXT_CHARS = 80_000
MAX_FILE_BYTES = 25 * 1024 * 1024
SUPPORTED_EXTENSIONS = {".txt", ".md", ".pdf", ".docx"}


class DocumentReadError(ValueError):
    """Erro amigável ao usuário durante a extração local de um arquivo."""


def extract_text(filename: str, data: bytes) -> str:
    """Extrai texto de TXT, Markdown, PDF e DOCX sem enviar o arquivo à API."""
    suffix = Path(filename).suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise DocumentReadError("Formato não suportado. Use TXT, Markdown, PDF ou DOCX.")
    if len(data) > MAX_FILE_BYTES:
        raise DocumentReadError("O arquivo passa do limite de 25 MB.")

    try:
        if suffix in {".txt", ".md"}:
            text = data.decode("utf-8-sig")
        elif suffix == ".pdf":
            with fitz.open(stream=data, filetype="pdf") as pdf:
                text = "\n\n".join(page.get_text("text") for page in pdf)
        else:
            document = Document(BytesIO(data))
            paragraphs = [paragraph.text for paragraph in document.paragraphs if paragraph.text.strip()]
            tables = [" | ".join(cell.text.strip() for cell in row.cells) for table in document.tables for row in table.rows]
            text = "\n".join([*paragraphs, *tables])
    except UnicodeDecodeError as exc:
        raise DocumentReadError("Não consegui ler o texto. Salve o arquivo em UTF-8 e tente novamente.") from exc
    except Exception as exc:
        raise DocumentReadError("O arquivo parece estar danificado ou protegido por senha.") from exc

    text = "\n".join(line.rstrip() for line in text.splitlines()).strip()
    if not text:
        if suffix == ".pdf":
            raise DocumentReadError("Não encontrei texto selecionável neste PDF. PDFs digitalizados precisam de OCR antes do envio.")
        raise DocumentReadError("O arquivo não contém texto para estudar.")
    if len(text) > MAX_TEXT_CHARS:
        raise DocumentReadError(
            f"O documento tem {len(text):,} caracteres. Para manter o pedido claro, divida o material em partes de até {MAX_TEXT_CHARS:,} caracteres."
        )
    return text