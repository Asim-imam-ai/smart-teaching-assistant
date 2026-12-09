def recommend(progress: list[dict]) -> list[dict]:
    items = sorted(progress, key=lambda p: (p["mastery_score"], p["answered"]))
    return [{"topic": item["topic_title"], "reason":
             f"You answered {item['correct']} of {item['answered']} graded MCQs correctly.",
             "difficulty": "easy" if item["mastery_score"] < .5 else "mixed",
             "priority": "high" if item["mastery_score"] < .6 else "medium"}
            for item in items if item["answered"] >= 2 and item["mastery_score"] < .8][:5]
