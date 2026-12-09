from app.learning.mastery_tracker import summarize_attempts, normalized_topic
from app.learning.recommendation_engine import recommend
from app.learning.difficulty_adapter import choose_difficulty
from app.memory.conversation_memory import history_window
from app.approvals.workflow import ensure_transition
import pytest

def test_mastery_scoring():
    result = summarize_attempts([("Biology", True), ("Biology", False), ("Math", True)])
    assert result["Biology"] == (2, 1, .5)
    assert normalized_topic("  CELL   Division ") == "cell division"

def test_adaptation():
    assert choose_difficulty(.2) == "easy"
    assert choose_difficulty(.7) == "mixed"
    assert choose_difficulty(.9) == "hard"

def test_recommendations():
    rec = recommend([{"topic_title": "Cells", "answered": 3, "correct": 1, "mastery_score": .333}])
    assert rec[0]["priority"] == "high"

def test_conversation_window():
    items = [{"role":"system", "content":"do not keep"}, {"role":"user", "content":"hello"}]
    assert history_window(items) == [{"role":"user", "content":"hello"}]

def test_approval_transitions():
    ensure_transition("pending", "approved")
    with pytest.raises(ValueError): ensure_transition("approved", "rejected")
