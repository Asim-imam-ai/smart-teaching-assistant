"""Internal AI output contracts: answers never leave via practice DTOs."""
from pydantic import BaseModel, Field, model_validator

class MCQ(BaseModel):
    question: str = Field(min_length=10, max_length=1000)
    options: list[str] = Field(min_length=4,max_length=4)
    correct_index: int = Field(ge=0,le=3)
    explanation: str = Field(min_length=5)
    topic: str = Field(min_length=2)
    source_chunk_ids: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def unique_options(self):
        options=[x.strip().casefold() for x in self.options]
        if any(not x for x in options) or len(set(options)) != 4:
            raise ValueError("Four distinct nonempty options required")
        return self

class ShortQuestion(BaseModel):
    question: str = Field(min_length=10)
    answer: str = Field(min_length=10)
    key_concepts: list[str] = Field(min_length=1)
    topic: str = Field(min_length=2)
    source_chunk_ids: list[str] = Field(default_factory=list)

class LongQuestion(BaseModel):
    question: str = Field(min_length=10)
    answer: str = Field(min_length=100)
    marking_points: list[str] = Field(min_length=3)
    topic: str = Field(min_length=2)
    source_chunk_ids: list[str] = Field(default_factory=list)

class GeneratedAssessment(BaseModel):
    title: str = Field(min_length=3, max_length=160)
    mcqs: list[MCQ] = Field(min_length=5,max_length=20)
    short_questions: list[ShortQuestion] = Field(min_length=3,max_length=3)
    long_question: LongQuestion
