from io import BytesIO
from pypdf import PdfReader

def parse_pdf(raw: bytes) -> list[dict]:
    reader = PdfReader(BytesIO(raw), strict=False)
    if reader.is_encrypted: raise ValueError("Encrypted PDFs are not supported")
    if len(reader.pages) > 300: raise ValueError("PDF page limit is 300")
    return [{"page_number": i+1, "text": page.extract_text() or "", "section": None}
            for i, page in enumerate(reader.pages)]
