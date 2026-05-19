from ai.pinecone_client import (
    pinecone_index)


def upsert_vectors(
    ids,
    embeddings,
    metadatas
):
    """
    Upsert vectors into Pinecone.
    """

    # pinecone_index.upsert(
    #     vectors=zip(ids, embeddings, metadatas)
    # )
    
    
    pinecone_index.upsert(   
        vectors=[(id, embedding, metadata) for id, embedding, metadata in zip(ids, embeddings, metadatas)]
)