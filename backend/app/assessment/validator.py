import re
from app.assessment.schemas import GeneratedAssessment


def _normalize_chunk_id(raw: str) -> str:
    value = raw.strip()
    if value.startswith("[") and value.endswith("]"):
        value = value[1:-1].strip()
    if value.lower().startswith("chunk_id="):
        value = value.split("=", 1)[1].strip()
    return value


def validate_assessment(data: GeneratedAssessment, expected_mcqs: int,
                        evidence_ids: set[str] | None = None) -> None:
    if len(data.mcqs) != expected_mcqs or len(data.short_questions) != 3:
        raise ValueError(
            f"Incorrect question counts: expected {expected_mcqs} MCQs and 3 short questions, "
            f"got {len(data.mcqs)} MCQs and {len(data.short_questions)} short questions"
        )
    questions = [x.question for x in data.mcqs] + [x.question for x in data.short_questions] + [data.long_question.question]
    normalized = [re.sub(r"\W+", " ", q).casefold().strip() for q in questions]
    if len(normalized) != len(set(normalized)):
        raise ValueError("Duplicate questions generated")
    if evidence_ids is not None:
        citation_errors: list[str] = []
        labeled_items = (
            [(f"MCQ #{i}", item) for i, item in enumerate(data.mcqs, 1)]
            + [(f"Short question #{i}", item) for i, item in enumerate(data.short_questions, 1)]
            + [("Long question", data.long_question)]
        )
        for label, item in labeled_items:
            cleaned = list(dict.fromkeys(
                cid for cid in (_normalize_chunk_id(raw) for raw in item.source_chunk_ids) if cid
            ))
            item.source_chunk_ids = cleaned
            if not cleaned:
                citation_errors.append(f"{label} has no source_chunk_ids")
            else:
                invalid = [cid for cid in cleaned if cid not in evidence_ids]
                if invalid:
                    citation_errors.append(f"{label} has invalid source_chunk_ids {invalid}")
        if citation_errors:
            raise ValueError(
                "Grounded question has missing/invalid citation: " + "; ".join(citation_errors)
            )
