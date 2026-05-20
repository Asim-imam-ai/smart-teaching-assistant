from datetime import datetime
from typing import Any, Dict
from bson import ObjectId
from fastapi import (APIRouter, Depends, HTTPException, status)
from ai.rag_service import (answer_query, generate_quiz)
from db.collections import (chat_history_collection, quizzes_collection, quiz_history_collection)
from routes.auth_routes import (authenticate_user)
from schemas.chat_schema import ( ChatRequestSchema,ChatResponseSchema)
from schemas.quiz_schema import (QuizRequestSchema, QuizAnswerRequestSchema, QuizResponseSchema, QuizHistoryResponseSchema)
from schemas.response_schema import (MessageResponseSchema)
router = APIRouter(
    prefix="/learning",
    tags=["Learning"]
)


# ==========================================
# Chat Endpoint
# ==========================================

@router.post(
    "/chat",
    response_model=ChatResponseSchema,
    status_code=status.HTTP_200_OK
)
async def chat(
    payload: ChatRequestSchema,
    current_user: Dict[str, Any] = Depends(
        authenticate_user
    )
):
    """
    Ask questions using the RAG pipeline.
    """

    # ======================================
    # Allow Only Students
    # ======================================

    if current_user["role"] != "Student":

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only students can ask questions."
        )

    # ======================================
    # Generate Answer
    # ======================================

    response = await answer_query(
        query=payload.query,
        user_role=current_user["role"],
        user_grade=current_user["grade"]
    )

    # ======================================
    # Save Chat History
    # ======================================

    chat_history_collection.insert_one(
        {
            "user_id": current_user["user_id"],
            "query": payload.query,
            "response": response["answer"],
            "sources": response["sources"],
            "created_at": datetime.utcnow()
        }
    )

    # ======================================
    # Return Response
    # ======================================

    return ChatResponseSchema(
        answer=response["answer"],
        sources=response["sources"]
    )


# ==========================================
# Quiz Generation Endpoint
# ==========================================

@router.post(
    "/quiz",
    response_model=QuizResponseSchema,
    status_code=status.HTTP_201_CREATED
)
async def create_quiz(
    payload: QuizRequestSchema,
    current_user: Dict[str, Any] = Depends(
        authenticate_user
    )
):
    """
    Generate quiz questions using RAG.
    """

    # ======================================
    # Allow Only Students
    # ======================================

    if current_user["role"] != "Student":

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only students can generate quizzes."
        )

    # ======================================
    # Generate Quiz
    # ======================================

    response = await generate_quiz(
        topic=payload.topic,
        user_role=current_user["role"],
        user_grade=current_user["grade"],
        num_questions=payload.num_questions if payload.num_questions is not None else 3
    )

    # ======================================
    # Save Quiz
    # ======================================

    quiz_document = {
        "user_id": current_user["user_id"],
        "topic": payload.topic,
        "quiz_data": response["quiz"],
        "sources": response["sources"],
        "created_at": datetime.utcnow()
    }

    result = quizzes_collection.insert_one(
        quiz_document
    )

    # ======================================
    # Return Response
    # ======================================

    return QuizResponseSchema(
        quiz=response["quiz"],
        sources=response["sources"],
        quiz_id=str(result.inserted_id)
    )


# ==========================================
# Quiz Evaluation Endpoint
# ==========================================

@router.post(
    "/quiz/check",
    response_model=QuizHistoryResponseSchema,
    status_code=status.HTTP_200_OK
)
async def check_quiz_answers(
    payload: QuizAnswerRequestSchema,
    current_user: Dict[str, Any] = Depends(
        authenticate_user
    )
):
    """
    Evaluate submitted quiz answers.
    """

    # ======================================
    # Find Quiz
    # ======================================

    quiz_document = quizzes_collection.find_one(
        {
            "_id": ObjectId(payload.quiz_id)
        }
    )

    if not quiz_document:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Quiz not found."
        )

    # ======================================
    # Ownership Validation
    # ======================================

    if (
        quiz_document["user_id"]
        != current_user["user_id"]
    ):

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Unauthorized access."
        )

    # ======================================
    # Extract Correct Answers
    # ======================================

    correct_answers = []

    for line in quiz_document[
        "quiz_data"
    ].split("\n"):

        if line.startswith(
            "Correct Answer:"
        ):

            correct_answers.append(
                line.split(":")[1]
                .strip()
                .upper()[0]
            )

    # ======================================
    # Validate Answer Count
    # ======================================

    if (
        len(payload.answers)
        != len(correct_answers)
    ):

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Answer count mismatch."
        )

    # ======================================
    # Calculate Score
    # ======================================

    score = 0

    results = []

    for index, answer in enumerate(
        payload.answers
    ):

        normalized_answer = (
            answer.strip().upper()
        )

        is_correct = (
            normalized_answer
            == correct_answers[index]
        )

        if is_correct:
            score += 1

        results.append(
            {
                "question_number": index + 1,
                "user_answer": normalized_answer,
                "correct_answer": (
                    correct_answers[index]
                ),
                "is_correct": is_correct
            }
        )

    # ======================================
    # Save Quiz Attempt
    # ======================================

    quiz_history_collection.insert_one(
        {
            "user_id": current_user["user_id"],
            "quiz_id": payload.quiz_id,
            "topic": quiz_document["topic"],
            "score": score,
            "total_questions": len(
                correct_answers
            ),
            "results": results,
            "quiz_content": quiz_document[
                "quiz_data"
            ],
            "created_at": datetime.utcnow()
        }
    )

    # ======================================
    # Return Final Score
    # ======================================

    return {
        "message": (
            f"Quiz completed successfully. "
            f"You scored {score}/"
            f"{len(correct_answers)}"
        ),
        "score": score,
        "total_questions": len(
            correct_answers
        ),
        "results": results
    }


# ==========================================
# Quiz History Endpoint
# ==========================================

@router.get(
    "/quiz/history",
    response_model=QuizHistoryResponseSchema,
    status_code=status.HTTP_200_OK
)
async def get_quiz_history(
    current_user: Dict[str, Any] = Depends(
        authenticate_user
    )
):
    """
    Retrieve quiz attempt history.
    """

    # ======================================
    # Allow Only Students
    # ======================================

    if current_user["role"] != "Student":

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=(
                "Only students can "
                "view quiz history."
            )
        )

    # ======================================
    # Fetch Quiz History
    # ======================================

    cursor = (
        quiz_history_collection
        .find(
            {
                "user_id": current_user[
                    "user_id"
                ]
            }
        )
        .sort("created_at", -1)
    )

    history = []

    for document in cursor:

        history.append(
            {
                "id": str(document["_id"]),
                "quiz_id": str(
                    document["quiz_id"]
                ),
                "topic": document["topic"],
                "score": document["score"],
                "total_questions": document[
                    "total_questions"
                ],
                "results": document["results"],
                "created_at": document[
                    "created_at"
                ]
            }
        )

    # ======================================
    # Return History
    # ======================================

    return QuizHistoryResponseSchema(
        message=(
            f"Found {len(history)} "
            f"quiz attempts."
        ),
        history=history
    )