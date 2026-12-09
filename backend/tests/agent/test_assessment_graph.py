import pytest
pytest.importorskip("langgraph")
from app.agents.graphs.assessment_graph import build_assessment_graph
from app.agents.nodes import generate_questions
from app.assessment.schemas import GeneratedAssessment

@pytest.mark.asyncio
async def test_assessment_graph(monkeypatch):
    async def mock_generate(*args, **kwargs):
        return GeneratedAssessment.model_validate({
            "title":"Photosynthesis", "mcqs":[{
                "question":f"What is photosynthesis process number {i}?",
                "options":["Sunlight", "Fuel", "Electricity", "Salt"],
                "correct_index":0, "explanation":"Plants convert sunlight to chemical energy.",
                "topic":"Photosynthesis", "source_chunk_ids": []} for i in range(5)],
            "short_questions":[{"question": f"Explain how light contributes to process {i}.",
                "answer":"Light supplies energy to drive chemical reactions.",
                "key_concepts":["light"], "topic":"Photosynthesis", "source_chunk_ids":[]} for i in range(3)],
            "long_question":{"question":"Explain the main stages of photosynthesis in plants.",
                "answer":"Light energy is absorbed in chloroplasts and used to drive reactions. "*3,
                "marking_points":["light", "water", "carbon dioxide"],
                "topic":"Photosynthesis", "source_chunk_ids":[]}})
    monkeypatch.setattr(generate_questions, "generate_assessment", mock_generate)
    result = await build_assessment_graph().ainvoke({"topics":["Photosynthesis"], "subject":"Biology",
        "grade":"8", "difficulty":"mixed", "language":"en", "mcq_count":5, "evidence":None,"retries":0})
    assert result["status"] == "completed"
    assert len(result["result"]["short_questions"]) == 3
