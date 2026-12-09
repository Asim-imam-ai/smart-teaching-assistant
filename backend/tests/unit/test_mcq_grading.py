from app.assessment.grader import grade_mcq

def test_mcq_grading_deterministic():
    assert grade_mcq(2,2) is True
    assert grade_mcq(3,2) is False
    assert grade_mcq(None,2) is False
    assert grade_mcq(-1,2) is False
