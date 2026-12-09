def choose_difficulty(mastery_score: float) -> str:
    if not 0 <= mastery_score <= 1:
        raise ValueError("Mastery score must be between 0 and 1")
    return "easy" if mastery_score < .5 else ("mixed" if mastery_score < .8 else "hard")
