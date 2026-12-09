import pytest
from pydantic import ValidationError

from app.schemas.topics import TopicCreate


def payload():
    return {"title": "Biology revision", "subject": "Biology", "grade_level": "8",
            "topics": [" Photosynthesis ", "photosynthesis", "Chlorophyll"], "mcq_count": 10}


def test_normalizes_duplicate_topics():
    result = TopicCreate.model_validate(payload())
    assert result.topics == ["Photosynthesis", "Chlorophyll"]


@pytest.mark.parametrize("count", [0, 4, 21, 1000])
def test_rejects_mcq_counts_outside_range(count):
    data = payload() | {"mcq_count": count}
    with pytest.raises(ValidationError):
        TopicCreate.model_validate(data)


def test_requires_topics():
    with pytest.raises(ValidationError):
        TopicCreate.model_validate(payload() | {"topics": []})
