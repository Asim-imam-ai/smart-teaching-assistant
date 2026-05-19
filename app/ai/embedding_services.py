import asyncio

from langchain_openai import OpenAIEmbeddings


# OpenAI Embedding Model
embedding_model = OpenAIEmbeddings(
    model="text-embedding-3-small"
)


async def generate_embeddings(texts: list[str]):
    """
    Generate vector embeddings asynchronously.
    """

    return await asyncio.to_thread(
        embedding_model.embed_documents,
        texts
    )