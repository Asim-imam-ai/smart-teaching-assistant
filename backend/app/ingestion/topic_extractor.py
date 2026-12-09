import re
from app.ingestion.loaders.docx_loader import parse_docx
from app.ingestion.loaders.pdf_loader import parse_pdf
from app.ingestion.loaders.text_loader import parse_text

def extract_topic_lines(data: bytes, filename: str) -> list[str]:
    ending = filename.rsplit(".", 1)[-1].lower()
    parser = {"pdf": parse_pdf, "docx": parse_docx, "txt": parse_text}[ending]
    lines = "\n".join(p["text"] for p in parser(data)).splitlines()
    results, seen = [], set()
    for line in lines:
        value = re.sub(r"^\s*(?:[0-9]+(?:\.[0-9]+)*[.)]?|[-•*])\s*", "", line).strip()
        if 3 <= len(value) <= 130 and value.casefold() not in seen:
            seen.add(value.casefold()); results.append(value)
        if len(results) >= 30: break
    return results  # Heuristic only; user must review before submitting topics.
