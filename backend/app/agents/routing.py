from app.agents.state import AssessmentState, OrchestratorState

def assessment_after_verify(state: AssessmentState) -> str:
    if state.get("status") == "valid": return "finalize"
    if state.get("retries", 0) < 2: return "repair"
    return "failed"

def intent_route(state: OrchestratorState) -> str:
    intent = state.get("intent", "tutor")
    return intent if intent in {"assessment", "learning", "tutor"} else "tutor"
