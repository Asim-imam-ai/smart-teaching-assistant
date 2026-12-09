"""A full assessment and attempt workflow without external model calls."""
import pytest
from uuid import UUID
from tests.conftest import register,login,bearer
from tests.unit.test_assessment_schema import sample_assessment
import app.services.assessment_service as service

@pytest.mark.asyncio
async def test_generation_and_grading(client,session_factory,monkeypatch):
    email="assessment@example.com"
    await register(client,email)
    headers=bearer(await login(client,email))
    topic=await client.post("/api/v1/topics",headers=headers,json={
        "title":"Biology Review","subject":"Biology","grade_level":"8",
        "topics":["Photosynthesis"],"mcq_count":5})
    assert topic.status_code==201,topic.text
    async def enqueue(_id): return None
    async def fake_generate(**kwargs):return sample_assessment(kwargs["mcq_count"])
    monkeypatch.setattr(service,"enqueue_assessment",enqueue)
    monkeypatch.setattr(service,"generate_assessment",fake_generate)
    response=await client.post("/api/v1/assessments/generate",headers=headers,json={
        "topic_submission_id":topic.json()["id"],"mode":"general_knowledge"})
    assert response.status_code==202,response.text
    assessment_id=response.json()["id"]
    async with session_factory() as db:
        await service.AssessmentService(db).process(UUID(assessment_id))
    view=await client.get("/api/v1/assessments/"+assessment_id,headers=headers)
    assert view.status_code==200,view.text
    questions=view.json()["questions"]
    assert len(questions)==9
    assert all(q["correct_index"] is None and q["model_answer"] is None for q in questions)
    study=await client.get("/api/v1/assessments/"+assessment_id+"/study",headers=headers)
    assert study.status_code==200
    assert study.json()["questions"][0]["correct_index"]==2
    start=await client.post(f"/api/v1/assessments/{assessment_id}/attempts",headers=headers)
    assert start.status_code==201,start.text
    answer_payload={"answers":[
        {"question_id":q["id"],**({"selected_index":2} if q["kind"]=="mcq" else {"text_answer":"Light energy is used by plants."})}
        for q in questions]}
    finished=await client.post(f"/api/v1/attempts/{start.json()['id']}/submit",headers=headers,json=answer_payload)
    assert finished.status_code==200,finished.text
    assert finished.json()["mcq_correct"]==5
    assert finished.json()["mcq_total"]==5
