import asyncio
from typing import Any
# from embedding_services import generate_embeddings  
from .embedding_services import generate_embeddings
from .pinecone_client import pinecone_index
from db.collections import chunk_collection



# ==========================================
# Retrieve Relevant Context
# ==========================================

async def retrieve_context(query: str, user_role: str, user_grade: int, top_k: int = 5) -> dict[str, Any]:
    """
    Retrieve relevant document chunks
    from Pinecone and MongoDB.

    Flow:
    1. Convert user query into embedding
    2. Search Pinecone vector database
    3. Get matching chunk IDs
    4. Retrieve full text from MongoDB
    5. Build final context string
    """

    # ======================================
    # Step 1: Generate Query Embedding
    # ======================================

    embedding = await generate_embeddings(
        [query]
    )

    # ======================================
    # Step 2: Search Pinecone
    # ======================================

    flattened_embedding = [item for sublist in embedding for item in sublist]


    results = await asyncio.to_thread(

        # Pinecone query function
        pinecone_index.query,

        # Query vector embedding
        vector=flattened_embedding,

        # Number of similar chunks to retrieve
        top_k=top_k,

        # Include metadata in results
        include_metadata=True,

        # Apply filtering rules
        filter={

            # Match only same grade
            "grade": user_grade,

            # Allow:
            # - Public documents
            # - User role documents
            "role": {
                "$in": [
                    "Public",
                    user_role
                ]
            }
        }
    )

    # ======================================
    # Step 3: Validation Check
    # ======================================

    if not results.get("matches"):

        return {
            "context": "",
            "sources": []
        }

    # ======================================
    # Step 4: Extract Chunk IDs
    # ======================================

    chunk_ids = [
        match["id"]
        for match in results["matches"]
    ]


    # ======================================
    # Step 5: Fetch Documents From MongoDB
    # ======================================

    # Pinecone stores embeddings only.
    #
    # MongoDB stores:
    # - Full chunk text
    # - Source filename
    # - Metadata

    documents = list(
        chunk_collection.find(
            {
                "chunk_id": {
                    "$in": chunk_ids
                }
            }
        )
    )

    # ======================================
    # Step 6: Validate MongoDB Results
    # ======================================

    if not documents:

        return {
            "context": "",
            "sources": []
        }

    # ======================================
    # Step 7: Preserve Pinecone Search Order
    # ======================================



    document_map = {
        document["chunk_id"]: document
        for document in documents
    }

    # Reorder documents according
    # to Pinecone similarity ranking.

    ordered_documents = [
        document_map[chunk_id]
        for chunk_id in chunk_ids
        if chunk_id in document_map
    ]

    # ======================================
    # Step 8: Build Final Context
    # ======================================


    context = "\n\n".join(
        document["text"]
        for document in ordered_documents
    )

    # ======================================
    # Step 9: Extract Unique Sources
    # ======================================


    sources = list(
        {
            document["source"]
            for document in ordered_documents
        }
    )

    # ======================================
    # Step 10: Return Final Response
    # ======================================

    return {

        # Final combined context
        "context": context,

        # Source document names
        "sources": sources
    }