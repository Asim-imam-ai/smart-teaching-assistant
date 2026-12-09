from app.agents.state import AssessmentState

def normalize_topics(state: AssessmentState) -> dict:
    normalized = list(dict.fromkeys(t.strip() for t in state["topics"] if t.strip()))
    if not normalized or len(normalized) > 30:
        raise ValueError("1–30 valid topics are required")
    if not 5 <= state["mcq_count"] <= 20:
        raise ValueError("Requested MCQ count must be 5–20")
    return {"topics": normalized}
