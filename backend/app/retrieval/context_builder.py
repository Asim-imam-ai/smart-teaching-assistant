from app.retrieval.citations import Evidence

def build_context(chunks: list[Evidence], max_chars: int = 18000) -> str:
    blocks=[]; length=0
    for chunk in chunks:
        block = f"[chunk_id={chunk.chunk_id}; document_id={chunk.document_id}; page={chunk.page_number}]\n{chunk.text}"
        if length + len(block) > max_chars: break
        blocks.append(block); length += len(block)
    return "\n\n".join(blocks)
