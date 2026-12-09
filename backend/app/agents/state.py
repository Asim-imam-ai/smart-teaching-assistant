from typing import Literal, TypedDict

class AssessmentState(TypedDict, total=False):
    topics: list[str]
    subject: str
    grade: str
    difficulty: str
    language: str
    mcq_count: int
    evidence: list[dict] | None
    blueprint: dict
    result: dict
    errors: list[str]
    retries: int
    status: str

class TutorState(TypedDict, total=False):
    question: str
    course_id: str | None
    document_ids: list[str]
    history: list[dict]
    evidence: list[dict]
    answer: str
    citations: list[dict]
    source_mode: str

class LearningState(TypedDict, total=False):
    progress: list[dict]
    recommendations: list[dict]
    summary: str

class OrchestratorState(TypedDict, total=False):
    intent: Literal["assessment", "tutor", "learning"]
    request: dict
    response: dict
