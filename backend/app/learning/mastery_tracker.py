"""Conservative transparent scoring; only deterministically graded MCQs contribute."""
from collections import defaultdict
from typing import Iterable

def summarize_attempts(records: Iterable[tuple[str, bool]]) -> dict[str, tuple[int, int, float]]:
    counts = defaultdict(lambda: [0, 0])
    for topic, correct in records:
        key = topic.strip()
        counts[key][0] += 1
        counts[key][1] += int(correct)
    return {k: (v[0], v[1], round(v[1] / v[0], 4)) for k, v in counts.items() if v[0]}

def normalized_topic(topic: str) -> str:
    return " ".join(topic.casefold().split())[:180]
