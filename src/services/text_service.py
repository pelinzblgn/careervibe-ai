from __future__ import annotations
import re
from io import BytesIO
from pathlib import Path
from docx import Document
from pypdf import PdfReader
from src.core.config import settings

SUPPORTED_EXTENSIONS={".pdf",".docx",".txt"}
class TextExtractionError(ValueError): pass

def extract_text_from_bytes(filename:str,data:bytes)->str:
    if len(data)>settings.max_upload_mb*1024*1024:
        raise TextExtractionError(f"Dosya {settings.max_upload_mb} MB yükleme sınırını aşıyor.")
    suffix=Path(filename).suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise TextExtractionError("Yalnızca PDF, DOCX ve TXT dosyaları destekleniyor.")
    try:
        if suffix==".txt":
            text=data.decode("utf-8",errors="replace")
        elif suffix==".docx":
            doc=Document(BytesIO(data))
            parts=[p.text.strip() for p in doc.paragraphs if p.text.strip()]
            for table in doc.tables:
                for row in table.rows:
                    cells=[c.text.strip() for c in row.cells if c.text.strip()]
                    if cells: parts.append(" | ".join(cells))
            text="\n".join(parts)
        else:
            reader=PdfReader(BytesIO(data))
            text="\n".join((p.extract_text() or "").strip() for p in reader.pages)
    except Exception as exc:
        raise TextExtractionError(f"CV okunamadı: {exc}") from exc
    text=sanitize_text(text)
    if len(text)<80:
        raise TextExtractionError("CV içinde yeterli okunabilir metin bulunamadı. Metin tabanlı PDF veya DOCX kullanın.")
    return text

def sanitize_text(text:str)->str:
    text=text.replace("\x00"," ")
    text=re.sub(r"[ \t]+"," ",text)
    text=re.sub(r"\n{3,}","\n\n",text)
    return text.strip()[:settings.max_text_chars]
