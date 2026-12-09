from app.agents.state import AssessmentState
from app.assessment.schemas import GeneratedAssessment
from app.assessment.validator import validate_assessment

def verify_questions(state: AssessmentState) -> dict:
    try:
        data = GeneratedAssessment.model_validate(state.get("result"))
        evidence = state.get("evidence")
        ids = {e["chunk_id"] for e in evidence} if evidence is not None else None
        validate_assessment(data, state["mcq_count"], ids)
    except (ValueError, TypeError, KeyError) as exc:
        return {"status": "invalid", "errors": [str(exc)[:500]]}
    return {"status": "valid", "errors": []}
