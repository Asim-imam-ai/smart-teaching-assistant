import pytest
from pydantic import ValidationError
from app.assessment.schemas import MCQ, GeneratedAssessment, ShortQuestion, LongQuestion

def sample_assessment(count=5):
    mcqs=[MCQ(question=f"What is example number {i} asking about?",
              options=["Water", "Soil", "Light", "Heat"],correct_index=2,
              explanation="Light supplies necessary energy", topic="Photosynthesis") for i in range(count)]
    shorts=[ShortQuestion(question=f"Explain the role of light in process {i}?",
                          answer="Light provides energy for photosynthesis.",key_concepts=["energy"],topic="Photosynthesis") for i in range(3)]
    long=LongQuestion(question="Describe how photosynthesis works and why plants need it?",
                      answer="Photosynthesis converts light energy into chemical energy. " * 4,
                      marking_points=["Light", "Carbon dioxide", "Water"],topic="Photosynthesis")
    return GeneratedAssessment(title="Photosynthesis Review",mcqs=mcqs,short_questions=shorts,long_question=long)

def test_expected_shape():
    obj=sample_assessment(10)
    assert len(obj.mcqs)==10 and len(obj.short_questions)==3
    assert obj.long_question.marking_points

def test_duplicate_options_rejected():
    with pytest.raises(ValidationError):
        MCQ(question="What is the primary source of energy?",options=["Light"]*4,
            correct_index=0,explanation="Plants require light",topic="Botany")
