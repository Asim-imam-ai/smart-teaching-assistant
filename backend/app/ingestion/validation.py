"""Bounded file bytes, recognized signatures, never use filename for storage paths."""
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, BadZipFile
from fastapi import HTTPException, UploadFile
from app.core.config import get_settings

ALLOWED = {".pdf": "application/pdf", ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document", ".txt": "text/plain"}

async def read_validated_file(upload: UploadFile) -> tuple[bytes, str, str]:
    filename = Path((upload.filename or "").replace("\\", "/")).name
    suffix = Path(filename).suffix.lower()
    if suffix not in ALLOWED or not filename or len(filename) > 200:
        raise HTTPException(422, detail="Only PDF, DOCX, and TXT files supported")
    limit = get_settings().max_document_mb * 1024 * 1024
    contents = await upload.read(limit+1)
    if len(contents) == 0 or len(contents) > limit:
        raise HTTPException(413, detail="Empty or oversized file")
    if suffix == ".pdf" and not contents.startswith(b"%PDF-"):
        raise HTTPException(422, detail="Invalid PDF signature")
    if suffix == ".docx":
        if not contents.startswith(b"PK"):
            raise HTTPException(422, detail="Invalid DOCX signature")
        try:
            with ZipFile(BytesIO(contents)) as z:
                if "[Content_Types].xml" not in z.namelist() or not any(n.startswith("word/") for n in z.namelist()):
                    raise ValueError("Not a DOCX")
                if any("vbaProject" in n for n in z.namelist()): raise ValueError("Macro-enabled files are disallowed")
                if len(z.infolist()) > 1500 or sum(x.file_size for x in z.infolist()) > 25 * 1024 * 1024:
                    raise ValueError("DOCX too large when unpacked")
        except (BadZipFile, ValueError) as exc:
            raise HTTPException(422, detail="Invalid or unsafe DOCX") from exc
    if suffix == ".txt":
        try: contents.decode("utf-8-sig")
        except UnicodeDecodeError as exc: raise HTTPException(422, detail="TXT must be UTF-8") from exc
    return contents, filename, ALLOWED[suffix]
