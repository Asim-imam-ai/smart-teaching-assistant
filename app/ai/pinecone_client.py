from pinecone import Pinecone

from core.config import settings


pc = Pinecone(
    api_key=settings.PINECONE_API_KEY
)

pinecone_index = pc.Index(
    settings.PINECONE_INDEX_NAME
)