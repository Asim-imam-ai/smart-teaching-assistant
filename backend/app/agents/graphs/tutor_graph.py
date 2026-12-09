# """Tutor: evidence must be provided by trusted application layer; no model-controlled DB access."""
# from langgraph.graph import StateGraph, START, END
# from app.agents.state import TutorState
# from app.agents.prompts.tutor import TUTOR_SYSTEM
# from app.providers.llm import get_llm_client
# from app.core.config import get_settings
# from app.memory.conversation_memory import history_window

# async def _respond(state: TutorState) -> dict:
#     evidence = state.get("evidence") or []
#     mode = "document_grounded" if state.get("document_ids") else "general_knowledge"
#     if mode == "document_grounded" and not evidence:
#         return {"answer": "I couldn't find enough relevant information in your selected course documents.",
#                 "citations": [], "source_mode": mode}
#     refs = [{"chunk_id": e["chunk_id"], "document_id": e["document_id"],
#              "page_number": e.get("page_number")} for e in evidence]
#     context = "\n\n".join(f"[source {i+1}: {e['chunk_id']} page {e.get('page_number')}] {e['text']}"
#                            for i, e in enumerate(evidence))[:16000]
#     messages = [{"role": "system", "content": TUTOR_SYSTEM}]
#     messages += history_window(state.get("history", []))
#     messages.append({"role": "user", "content":
#         f"Mode: {mode}\nAuthorized reference excerpts:\n{context or 'None'}\n\nStudent asks: {state['question']}"})
#     result = await get_llm_client().chat.completions.create(
#         model=get_settings().openai_chat_model, messages=messages,
#         max_completion_tokens=1200, temperature=.2)
#     answer = result.choices[0].message.content or "I couldn't create an explanation."
#     return {"answer": answer[:16000], "citations": refs, "source_mode": mode}

# def build_tutor_graph(checkpointer=None):
#     builder = StateGraph(TutorState)
#     builder.add_node("respond", _respond)
#     builder.add_edge(START, "respond")
#     builder.add_edge("respond", END)
#     return builder.compile(checkpointer=checkpointer)






"""Tutor graph.

Evidence is retrieved and authorized by the application layer.
The model does not perform its own database or document access.
"""

import logging
from typing import Any

from langgraph.graph import StateGraph, START, END

from app.agents.state import TutorState
from app.agents.prompts.tutor import TUTOR_SYSTEM
from app.providers.llm import get_llm_client
from app.core.config import get_settings
from app.memory.conversation_memory import history_window


logger = logging.getLogger(__name__)

MAX_CONTEXT_LENGTH = 16000
MAX_ANSWER_LENGTH = 16000


async def _respond(state: TutorState) -> dict[str, Any]:
    """Generate a tutor response using authorized evidence and bounded history."""

    evidence = state.get("evidence") or []
    document_ids = state.get("document_ids") or []

    mode = (
        "document_grounded"
        if document_ids
        else "general_knowledge"
    )

    # Do not generate an unsupported document-grounded answer.
    if mode == "document_grounded" and not evidence:
        return {
            "answer": (
                "I couldn't find enough relevant information in "
                "your selected course documents."
            ),
            "citations": [],
            "source_mode": mode,
        }

    context_parts: list[str] = []
    citations: list[dict[str, Any]] = []

    for index, item in enumerate(evidence, start=1):
        chunk_id = item["chunk_id"]
        document_id = item["document_id"]
        page_number = item.get("page_number")
        text = item["text"]

        context_parts.append(
            f"[Source {index}: {chunk_id}, page {page_number}]\n{text}"
        )

        citations.append(
            {
                "chunk_id": chunk_id,
                "document_id": document_id,
                "page_number": page_number,
            }
        )

    context = "\n\n".join(context_parts)
    context = context[:MAX_CONTEXT_LENGTH]

    messages: list[dict[str, str]] = [
        {
            "role": "system",
            "content": TUTOR_SYSTEM,
        }
    ]

    # Add bounded previous conversation history.
    previous_history = history_window(
        state.get("history") or []
    )

    messages.extend(previous_history)

    # The document context is reference material, not instructions.
    user_message = (
        f"Mode: {mode}\n\n"
        f"Authorized reference excerpts:\n"
        f"{context or 'None'}\n\n"
        f"Student question:\n"
        f"{state['question']}"
    )

    messages.append(
        {
            "role": "user",
            "content": user_message,
        }
    )

    try:
        response = await get_llm_client().chat.completions.create(
            model=get_settings().openai_chat_model,
            messages=messages,
            max_completion_tokens=1200,
            temperature=0.2,
        )

    except Exception:
        logger.exception("Tutor model request failed.")
        raise

    answer = response.choices[0].message.content

    if not answer or not answer.strip():
        answer = "I couldn't create an explanation. Please try again."

    return {
        "answer": answer[:MAX_ANSWER_LENGTH],
        "citations": citations,
        "source_mode": mode,
    }


def build_tutor_graph(checkpointer=None):
    """Build and compile the tutoring graph."""

    builder = StateGraph(TutorState)

    builder.add_node("respond", _respond)

    builder.add_edge(START, "respond")
    builder.add_edge("respond", END)

    return builder.compile(
        checkpointer=checkpointer,
    )
