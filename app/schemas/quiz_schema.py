from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class QuizRequestSchema(BaseModel):
    """
    Quiz generation request schema.
    """

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    topic: str = Field(
        ...,
        min_length=3,
        max_length=200
    )

    num_questions: Optional[int] = Field(
        default=3,
        ge=1,
        le=20
    )


class QuizAnswerRequestSchema(BaseModel):
    """
    Quiz answer submission schema.
    """

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    quiz_id: str = Field(
        ...,
        min_length=1
    )

    answers: List[str] = Field(
        ...,
        min_length=1
    )