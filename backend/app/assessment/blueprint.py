from collections import Counter

def build_blueprint(topics: list[str], mcq_count: int, difficulty: str, subject: str, grade: str) -> dict:
    if not topics or not 5 <= mcq_count <= 20: raise ValueError("Invalid assessment blueprint")
    distribution={topic: mcq_count//len(topics) for topic in topics}
    for topic in topics[:mcq_count % len(topics)]: distribution[topic] += 1
    return {"topics": topics, "mcqs_per_topic": distribution, "mcq_count": mcq_count,
            "short_count": 3, "long_count": 1, "difficulty": difficulty,
            "subject":subject, "grade":grade}
