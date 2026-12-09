from uuid import UUID
from pydantic import BaseModel

class Evidence(BaseModel):
    chunk_id: UUID
    document_id: UUID
    page_number: int | None = None
    text: str

def citations_for(chunks: list[Evidence]) -> list[dict]:
    return [{"chunk_id": str(c.chunk_id), "document_id": str(c.document_id), "page_number": c.page_number}
            for c in chunks]
