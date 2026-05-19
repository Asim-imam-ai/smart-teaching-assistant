import os
from pathlib import Path

from ai.embedding_services import (
    generate_embeddings
)
from ai.pdf_loader import (
    load_pdf_documents
)
from ai.text_splitter import (
    split_documents
)
from ai.pinecone_service import (
    upsert_vectors
)
from core.config import settings
from db.collections import chunk_collection


os.makedirs(
    settings.UPLOAD_DIR,
    exist_ok=True
)


async def ingest_documents(uploaded_files,role: str,doc_id: str,grade: int):
    """
    Ingest PDF documents into MongoDB and Pinecone.
    """
    for file in uploaded_files:
        save_path = (
            Path(settings.UPLOAD_DIR)
            / file.filename
        )

        with open(save_path, "wb") as buffer:
            buffer.write(file.file.read())

        documents = load_pdf_documents(
            str(save_path)
        )

        chunks = split_documents(documents)

        if not chunks:
            print(
                f"No text extracted from "
                f"{file.filename}"
            )
            continue

        chunk_documents = []

        for index, chunk in enumerate(chunks):

            chunk_documents.append({
                "chunk_id": f"{doc_id}-{index}",
                "doc_id": doc_id,
                "text": chunk.page_content,
                "page": int(
                    chunk.metadata.get("page", 0)
                ),
                "source": file.filename,
                "grade": grade,
                "role": role
            })

        if chunk_documents:
            chunk_collection.insert_many(
                chunk_documents
            )

        texts = [
            chunk.page_content
            for chunk in chunks
        ]

        embeddings = await generate_embeddings(
            texts
        )

        ids = [
            f"{doc_id}-{index}"
            for index in range(len(embeddings))
        ]

        metadatas = [
            {
                "doc_id": doc_id,
                "page": int(
                    chunks[index].metadata.get(
                        "page",
                        0
                    )
                ),
                "source": file.filename,
                "grade": grade,
                "role": role
            }
            for index in range(len(embeddings))
        ]

        upsert_vectors(
            ids=ids,
            embeddings=embeddings,
            metadatas=metadatas
        )

        print(
            f"Successfully indexed "
            f"{file.filename}"
        )