import json
from types import SimpleNamespace
from uuid import UUID

import pytest
from fastapi import HTTPException

from app.agents.nodes.generate_questions import generate_questions
from app.assessment.generator import generate_assessment, language_instruction
from app.assessment.schemas import GeneratedAssessment
from app.assessment.validator import validate_assessment
from app.providers import llm
from app.retrieval.citations import Evidence


def _make_assessment_dict(
    mcq_count: int = 10,
    chunk_ids: list[str] | None = None,
    language: str = "en",
) -> dict:
    ids = [] if chunk_ids is None else list(chunk_ids)
    if language == "ur":
        return {
            "title": "مشین لرننگ کا جائزہ",
            "mcqs": [
                {
                    "question": f"سوال نمبر {i + 1}: مشین لرننگ میں بنیادی تصور کیا ہے؟",
                    "options": [
                        f"پہلا درست جواب {i + 1}",
                        f"دوسرا متبادل جواب {i + 1}",
                        f"تیسرا متبادل جواب {i + 1}",
                        f"چوتھا متبادل جواب {i + 1}",
                    ],
                    "correct_index": 0,
                    "explanation": "یہ وضاحت دستاویز کے حوالے سے اردو میں لکھی گئی ہے۔",
                    "topic": "مشین لرننگ",
                    "source_chunk_ids": list(ids),
                }
                for i in range(mcq_count)
            ],
            "short_questions": [
                {
                    "question": f"مختصر سوال نمبر {i + 1}: نگرانی شدہ سیکھنے کی وضاحت کریں؟",
                    "answer": "نگرانی شدہ سیکھنے میں ماڈل لیبل شدہ ڈیٹا سے سیکھتا ہے۔",
                    "key_concepts": ["لیبل شدہ ڈیٹا", "تربیت"],
                    "topic": "مشین لرننگ",
                    "source_chunk_ids": list(ids),
                }
                for i in range(3)
            ],
            "long_question": {
                "question": "تفصیلی سوال: ریٹریول آگمینٹڈ جنریشن کے مراحل اور فوائد بیان کریں۔",
                "answer": "ریٹریول آگمینٹڈ جنریشن دستاویزات سے متعلقہ معلومات حاصل کر کے جوابات کو مستند بناتا ہے اور غلط بیانی کو کم کرتا ہے۔ " * 2,
                "marking_points": ["دستاویز کی تلاش", "سیاق و سباق کی شمولیت", "درست حوالہ جات"],
                "topic": "مشین لرننگ",
                "source_chunk_ids": list(ids),
            },
        }
    return {
        "title": "Machine Learning Assessment",
        "mcqs": [
            {
                "question": f"Question {i + 1}: What is a core concept in machine learning?",
                "options": [
                    f"Option A {i + 1}",
                    f"Option B {i + 1}",
                    f"Option C {i + 1}",
                    f"Option D {i + 1}",
                ],
                "correct_index": 0,
                "explanation": "Grounded explanation from the reference material.",
                "topic": "Machine Learning",
                "source_chunk_ids": list(ids),
            }
            for i in range(mcq_count)
        ],
        "short_questions": [
            {
                "question": f"Short question {i + 1}: Explain supervised learning clearly.",
                "answer": "Supervised learning trains models using labeled input-output pairs.",
                "key_concepts": ["labeled data"],
                "topic": "Machine Learning",
                "source_chunk_ids": list(ids),
            }
            for i in range(3)
        ],
        "long_question": {
            "question": "Explain Retrieval-Augmented Generation and why citations matter.",
            "answer": "Retrieval-Augmented Generation retrieves relevant document chunks and grounds model answers in verifiable evidence. " * 2,
            "marking_points": ["retrieval", "grounding", "citations"],
            "topic": "Machine Learning",
            "source_chunk_ids": list(ids),
        },
    }


class _FakeCompletions:
    def __init__(self, responses: list[dict]):
        self._responses = list(responses)
        self.calls: list[dict] = []

    async def parse(self, **kwargs):
        self.calls.append(kwargs)
        payload = self._responses.pop(0)
        response_format = kwargs.get("response_format", llm._AssessmentOutput)
        parsed = response_format.model_validate(payload)
        return SimpleNamespace(
            choices=[
                SimpleNamespace(
                    finish_reason="stop",
                    message=SimpleNamespace(refusal=None, parsed=parsed),
                )
            ]
        )


def test_validator_normalizes_chunk_ids_and_reports_specific_missing_citation():
    cid = "11111111-1111-1111-1111-111111111111"
    data = GeneratedAssessment.model_validate(
        _make_assessment_dict(mcq_count=5, chunk_ids=[f"[chunk_id={cid}]", cid])
    )
    validate_assessment(data, 5, {cid})
    assert data.mcqs[0].source_chunk_ids == [cid]

    data.short_questions[1].source_chunk_ids = []
    with pytest.raises(ValueError, match=r"Grounded question has missing/invalid citation: Short question #2"):
        validate_assessment(data, 5, {cid})


def test_validator_rejects_invented_citations_on_mcq_short_and_long():
    cid = "11111111-1111-1111-1111-111111111111"
    fake = "99999999-9999-9999-9999-999999999999"

    bad_mcq = GeneratedAssessment.model_validate(_make_assessment_dict(mcq_count=5, chunk_ids=[cid]))
    bad_mcq.mcqs[2].source_chunk_ids = [fake]
    with pytest.raises(ValueError, match=r"MCQ #3 has invalid source_chunk_ids"):
        validate_assessment(bad_mcq, 5, {cid})

    bad_short = GeneratedAssessment.model_validate(_make_assessment_dict(mcq_count=5, chunk_ids=[cid]))
    bad_short.short_questions[0].source_chunk_ids = [fake]
    with pytest.raises(ValueError, match=r"Short question #1 has invalid source_chunk_ids"):
        validate_assessment(bad_short, 5, {cid})

    bad_long = GeneratedAssessment.model_validate(_make_assessment_dict(mcq_count=5, chunk_ids=[cid]))
    bad_long.long_question.source_chunk_ids = [fake]
    with pytest.raises(ValueError, match=r"Long question has invalid source_chunk_ids"):
        validate_assessment(bad_long, 5, {cid})


def test_build_output_models_constrains_chunk_ids_to_retrieved_enum():
    from openai.lib._pydantic import to_strict_json_schema

    cid_a = "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa"
    cid_b = "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb"
    assessment_model, missing_model = llm._build_output_models({cid_b, cid_a})
    schema = to_strict_json_schema(assessment_model)
    mcq_enum = schema["$defs"]["_GroundedMCQOutput"]["properties"]["source_chunk_ids"]["items"]["enum"]
    short_enum = schema["$defs"]["_GroundedShortOutput"]["properties"]["source_chunk_ids"]["items"]["enum"]
    long_enum = schema["$defs"]["_GroundedLongOutput"]["properties"]["source_chunk_ids"]["items"]["enum"]
    assert mcq_enum == [cid_a, cid_b]
    assert short_enum == [cid_a, cid_b]
    assert long_enum == [cid_a, cid_b]

    missing_schema = to_strict_json_schema(missing_model)
    assert missing_schema["$defs"]["_GroundedMCQOutput"]["properties"]["source_chunk_ids"]["items"]["enum"] == [cid_a, cid_b]

    unconstrained_a, unconstrained_m = llm._build_output_models(None)
    assert unconstrained_a is llm._AssessmentOutput
    assert unconstrained_m is llm._MissingQuestionsOutput


@pytest.mark.asyncio
async def test_generate_structured_assessment_retries_count_and_citation_failures(monkeypatch):
    cid = "22222222-2222-2222-2222-222222222222"
    # Attempt 1 returns 9 MCQs -> targeted completion generates the 1 missing MCQ.
    extra_mcq = _make_assessment_dict(mcq_count=1, chunk_ids=[cid], language="ur")["mcqs"][0]
    extra_mcq["question"] = "اضافی سوال: ریٹریول آگمینٹڈ جنریشن میں ویکٹر سرچ کیسے کام کرتی ہے؟"
    fake_completions = _FakeCompletions(
        [
            _make_assessment_dict(mcq_count=9, chunk_ids=[cid], language="ur"),
            {"mcqs": [extra_mcq], "short_questions": []},
        ]
    )
    fake_client = SimpleNamespace(beta=SimpleNamespace(chat=SimpleNamespace(completions=fake_completions)))
    monkeypatch.setattr(llm, "get_llm_client", lambda: fake_client)

    result = await llm.generate_structured_assessment(
        system="system",
        user="user",
        expected_mcq_count=10,
        max_attempts=3,
        allowed_chunk_ids={cid},
        language="ur",
    )

    assert len(result.mcqs) == 10
    assert len(result.short_questions) == 3
    assert len(fake_completions.calls) == 2
    completion_msg = fake_completions.calls[1]["messages"][-1]["content"]
    assert "Urdu" in completion_msg or "اردو" in completion_msg
    assert cid in completion_msg


@pytest.mark.asyncio
async def test_generate_structured_assessment_trims_excess_mcqs_and_shorts(monkeypatch):
    cid = "66666666-6666-6666-6666-666666666666"
    oversized = _make_assessment_dict(mcq_count=11, chunk_ids=[cid])
    oversized["short_questions"].append(
        {
            "question": "Extra short question 4: Explain vector embeddings.",
            "answer": "Vector embeddings represent text numerically in semantic space.",
            "key_concepts": ["embeddings"],
            "topic": "Machine Learning",
            "source_chunk_ids": [cid],
        }
    )
    fake_completions = _FakeCompletions([oversized])
    fake_client = SimpleNamespace(beta=SimpleNamespace(chat=SimpleNamespace(completions=fake_completions)))
    monkeypatch.setattr(llm, "get_llm_client", lambda: fake_client)

    result = await llm.generate_structured_assessment(
        system="system",
        user="user",
        expected_mcq_count=10,
        max_attempts=3,
        allowed_chunk_ids={cid},
        language="en",
    )

    assert len(result.mcqs) == 10
    assert len(result.short_questions) == 3
    assert len(fake_completions.calls) == 1
    assert all(q.source_chunk_ids == [cid] for q in [*result.mcqs, *result.short_questions, result.long_question])


@pytest.mark.asyncio
async def test_generate_structured_assessment_raises_after_exhausting_retries(monkeypatch):
    cid = "33333333-3333-3333-3333-333333333333"
    fake_completions = _FakeCompletions(
        [
            _make_assessment_dict(mcq_count=9, chunk_ids=[cid]),
            {"mcqs": [], "short_questions": []},
            _make_assessment_dict(mcq_count=9, chunk_ids=[cid]),
            {"mcqs": [], "short_questions": []},
        ]
    )
    fake_client = SimpleNamespace(beta=SimpleNamespace(chat=SimpleNamespace(completions=fake_completions)))
    monkeypatch.setattr(llm, "get_llm_client", lambda: fake_client)

    with pytest.raises(HTTPException) as exc_info:
        await llm.generate_structured_assessment(
            system="system",
            user="user",
            expected_mcq_count=10,
            max_attempts=2,
            allowed_chunk_ids={cid},
            language="en",
        )
    assert exc_info.value.status_code == 503


@pytest.mark.asyncio
@pytest.mark.parametrize("lang", ["en", "ur"])
async def test_generate_assessment_passes_language_and_grounded_citations(monkeypatch, lang):
    cid = UUID("44444444-4444-4444-4444-444444444444")
    doc_id = UUID("55555555-5555-5555-5555-555555555555")
    evidence = [Evidence(chunk_id=cid, document_id=doc_id, text="RAG grounds answers in chunks.", page_number=1)]

    fake_completions = _FakeCompletions([_make_assessment_dict(mcq_count=10, chunk_ids=[str(cid)], language=lang)])
    fake_client = SimpleNamespace(beta=SimpleNamespace(chat=SimpleNamespace(completions=fake_completions)))
    monkeypatch.setattr(llm, "get_llm_client", lambda: fake_client)

    result = await generate_assessment(
        topics=["RAG"],
        subject="Computer Science",
        grade="10",
        difficulty="mixed",
        language=lang,
        mcq_count=10,
        evidence=evidence,
    )

    assert len(result.mcqs) == 10
    assert len(result.short_questions) == 3
    assert all(q.source_chunk_ids == [str(cid)] for q in [*result.mcqs, *result.short_questions, result.long_question])

    sent_messages = fake_completions.calls[0]["messages"]
    system_prompt = sent_messages[0]["content"]
    user_payload = json.loads(sent_messages[1]["content"])

    assert user_payload["language"] == lang
    assert user_payload["allowed_chunk_ids"] == [str(cid)]
    assert language_instruction(lang) in system_prompt
    if lang == "ur":
        assert "اردو" in system_prompt
        assert result.title == "مشین لرننگ کا جائزہ"


@pytest.mark.asyncio
async def test_generate_questions_node_forwards_validation_feedback(monkeypatch):
    captured = {}

    async def fake_generate_assessment(**kwargs):
        captured.update(kwargs)
        return GeneratedAssessment.model_validate(_make_assessment_dict(mcq_count=5, chunk_ids=[]))

    monkeypatch.setattr("app.agents.nodes.generate_questions.generate_assessment", fake_generate_assessment)

    state = {
        "topics": ["Photosynthesis"],
        "subject": "Biology",
        "grade": "8",
        "difficulty": "mixed",
        "language": "ur",
        "mcq_count": 5,
        "evidence": None,
        "errors": ["Incorrect question counts"],
    }
    output = await generate_questions(state)
    assert output["status"] == "generated"
    assert captured["language"] == "ur"
    assert captured["validation_feedback"] == ["Incorrect question counts"]
