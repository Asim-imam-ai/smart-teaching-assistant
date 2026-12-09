from app.agents.state import AssessmentState
from app.assessment.blueprint import build_blueprint

def plan_assessment(state: AssessmentState) -> dict:
    return {"blueprint": build_blueprint(state["topics"], state["mcq_count"],
          state["difficulty"], state["subject"], state["grade"])}
