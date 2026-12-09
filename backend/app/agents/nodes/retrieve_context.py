from app.agents.state import AssessmentState

def retrieve_context(state: AssessmentState) -> dict:
    # Evidence supplied by the application layer after authorization; never trust LLM for access.
    if state.get("evidence") is not None and not state["evidence"]:
        raise ValueError("Insufficient authorized source material for grounded generation")
    return {"evidence": state.get("evidence")}
