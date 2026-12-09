from io import BytesIO
from docx import Document

def parse_docx(raw: bytes) -> list[dict]:
    document = Document(BytesIO(raw))
    text = "\n".join(p.text for p in document.paragraphs if p.text.strip())
    return [{"page_number": None, "text": text, "section": None}]
