import pytest
pytest.importorskip("langgraph")
from app.agents.graphs.tutor_graph import build_tutor_graph

@pytest.mark.asyncio
async def test_tutor_no_evidence_does_not_call_model():
    state = await build_tutor_graph().ainvoke({"question":"Explain cells", "document_ids":["some-id"],
                                               "evidence":[], "history":[]})
    assert state["source_mode"] == "document_grounded"
    assert "couldn't find" in state["answer"]
