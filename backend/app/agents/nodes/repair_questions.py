from app.agents.state import AssessmentState
from app.agents.nodes.generate_questions import generate_questions

async def repair_questions(state: AssessmentState) -> dict:
    result = await generate_questions(state)
    return {**result, "retries": state.get("retries", 0) + 1}
