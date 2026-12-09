from app.agents.state import AssessmentState

def finalize(state: AssessmentState) -> dict:
    if state.get("status") != "valid": raise ValueError("Assessment could not be validated")
    return {"status": "completed"}

def failed(state: AssessmentState) -> dict:
    return {"status": "failed"}
