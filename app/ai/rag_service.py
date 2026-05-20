import asyncio
from typing import Any
from pydantic import SecretStr
from langchain_groq import ChatGroq
from ai.prompts import (
    rag_prompt,
    quiz_prompt
)
from ai.retriever_service import (
    retrieve_context
)
from core.config import settings
llm = ChatGroq(
    temperature=0.3,
    model="llama-3.3-70b-versatile",
    api_key=SecretStr(settings.GROQ_API_KEY)
)


# ==========================================
# Build LangChain Pipelines
# ==========================================

rag_chain = rag_prompt | llm

quiz_chain = quiz_prompt | llm


# ==========================================
# Question Answering Service
# ==========================================

async def answer_query(
    query: str,
    user_role: str,
    user_grade: int
) -> dict[str, Any]:
    """
    Answer a user question using
    Retrieval-Augmented Generation (RAG).

    Flow:
    1. Retrieve relevant context
    2. Send context + question to LLM
    3. Generate grounded response
    """

    # ======================================
    # Step 1: Retrieve Relevant Context
    # ======================================


    retrieval_result = await retrieve_context(
        query=query,
        user_role=user_role,
        user_grade=user_grade
    )
    context = retrieval_result["context"]
    sources = retrieval_result["sources"]
    if not context:
        return {
            "answer": (
                "No relevant information found."
            ),
            "sources": []
        }
    # ======================================
    # Step 3: Generate LLM Response
    # ======================================

    response = await asyncio.to_thread(
        rag_chain.invoke,

        # Variables passed to prompt
        {
            "question": query,
            "context": context
        }
    )

    # ======================================
    # Step 4: Extract Response Text
    # ======================================
    answer_text = (
        response.content
        if hasattr(response, "content")
        else str(response)
    )

    # ======================================
    # Step 5: Return Final Response
    # ======================================

    return {

        # Generated answer
        "answer": answer_text,

        # Source document names
        "sources": sources
    }


# ==========================================
# Quiz Generation Service
# ==========================================

async def generate_quiz(
    topic: str,
    user_role: str,
    user_grade: int,
    num_questions: int = 3
) -> dict[str, Any]:
    """
    Generate quiz questions using RAG.

    Flow:
    1. Retrieve relevant context
    2. Send context to LLM
    3. Generate MCQ quiz
    """

    # ======================================
    # Step 1: Retrieve Context
    # ======================================

    retrieval_result = await retrieve_context(
        query=topic,
        user_role=user_role,
        user_grade=user_grade
    )

    # Extract retrieved context

    context = retrieval_result["context"]

    # Extract sources

    sources = retrieval_result["sources"]

    # ======================================
    # Step 2: Validation Check
    # ======================================

    if not context:

        return {
            "quiz": (
                "No relevant information found "
                "to generate quiz."
            ),
            "sources": []
        }

    # ======================================
    # Step 3: Generate Quiz
    # ======================================

    response = await asyncio.to_thread(
        quiz_chain.invoke,

        # Variables injected into prompt
        {
            "num_questions": num_questions,
            "context": context
        }
    )

    # ======================================
    # Step 4: Extract Quiz Text
    # ======================================

    quiz_text = (
        response.content
        if hasattr(response, "content")
        else str(response)
    )

    # ======================================
    # Step 5: Return Final Quiz
    # ======================================

    return {

        # Generated quiz text
        "quiz": quiz_text,

        # Related source documents
        "sources": sources
    }