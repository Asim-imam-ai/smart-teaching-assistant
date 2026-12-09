
def split_pages(pages: list[dict]) -> list[dict]:
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    splitter = RecursiveCharacterTextSplitter(chunk_size=3300, chunk_overlap=350)
    result = []
    for page in pages:
        for fragment in splitter.split_text(page["text"]):
            if fragment.strip():
                result.append({"text": fragment, "page_number": page.get("page_number"),
                               "section": page.get("section")})
    if len(result) > 2000: raise ValueError("Document exceeds maximum chunk count")
    return result
