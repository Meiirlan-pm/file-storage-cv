import os, json, subprocess, tempfile
from typing import Any, Dict
from PyPDF2 import PdfReader
from docx import Document

def extract_pdf(buf: bytes) -> Dict[str, Any]:
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as f:
        f.write(buf)
        f.flush()
        path = f.name
    try:
        reader = PdfReader(path)
        info = reader.metadata or {}
        return {
            "type": "pdf",
            "pages": len(reader.pages),
            "author": getattr(info, "author", None) or info.get("/Author"),
            "title": getattr(info, "title", None) or info.get("/Title"),
            "created": getattr(info, "creation_date", None) or info.get("/CreationDate"),
            "producer": getattr(info, "producer", None) or info.get("/Producer"),
        }
    finally:
        os.unlink(path)

def extract_docx(buf: bytes) -> Dict[str, Any]:
    with tempfile.NamedTemporaryFile(delete=False, suffix=".docx") as f:
        f.write(buf); f.flush(); path = f.name
    try:
        doc = Document(path)
        core = doc.core_properties
        # количество таблиц в документе
        tables_count = 0
        for tbl in doc.tables:
            tables_count += 1
        # пункты
        paragraphs = len(doc.paragraphs)
        return {
            "type": "docx",
            "paragraphs": paragraphs,
            "tables": tables_count,
            "title": core.title,
            "author": core.author,
            "created": core.created.isoformat() if core.created else None,
        }
    finally:
        os.unlink(path)

def convert_doc_to_docx(buf: bytes) -> bytes:
 
    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, "in.doc")
        with open(src, "wb") as f:
            f.write(buf)
        # конвертируем в docx с помощью libreoffice
        subprocess.run(
            ["libreoffice", "--headless", "--convert-to", "docx", "--outdir", tmp, src],
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE
        )
        out = os.path.join(tmp, "in.docx")
        with open(out, "rb") as f:
            return f.read()

def extract_doc(buf: bytes) -> Dict[str, Any]:
    try:
        docx_buf = convert_doc_to_docx(buf)
        return extract_docx(docx_buf) | {"converted_from": "doc"}
    except Exception as e:
        return {"type": "doc", "error": f"conversion_failed: {e.__class__.__name__}: {e}"}
