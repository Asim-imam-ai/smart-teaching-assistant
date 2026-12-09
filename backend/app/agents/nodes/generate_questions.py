from uuid import UUID
from app.agents.state import AssessmentState
from app.assessment.generator import generate_assessment
from app.retrieval.citations import Evidence

def decode_evidence(records: list[dict] | None) -> list[Evidence] | None:
    if records is None: return None
    return [Evidence(chunk_id=UUID(x["chunk_id"]), document_id=UUID(x["document_id"]),
                     text=x["text"], page_number=x.get("page_number")) for x in records]

async def generate_questions(state: AssessmentState) -> dict:
    output = await generate_assessment(topics=state["topics"], subject=state["subject"],
        grade=state["grade"], difficulty=state["difficulty"], language=state["language"],
        mcq_count=state["mcq_count"], evidence=decode_evidence(state.get("evidence")),
        validation_feedback=state.get("errors") or None)
    return {"result": output.model_dump(mode="json"), "errors": [], "status": "generated"}
