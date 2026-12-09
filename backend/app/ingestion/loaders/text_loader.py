def parse_text(raw: bytes) -> list[dict]:
    return [{"page_number": None, "text": raw.decode("utf-8-sig"), "section": None}]
