import pytest
from app.assessment.validator import validate_assessment
from tests.unit.test_assessment_schema import sample_assessment

def test_counts():
    validate_assessment(sample_assessment(10),10)
    with pytest.raises(ValueError): validate_assessment(sample_assessment(10),5)

def test_grounded_missing_citation_fails():
    with pytest.raises(ValueError): validate_assessment(sample_assessment(),5,{"chunk-1"})

def test_duplicate_questions_fails():
    assessment=sample_assessment()
    assessment.mcqs[1].question=assessment.mcqs[0].question
    with pytest.raises(ValueError):validate_assessment(assessment,5)
