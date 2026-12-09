def grade_mcq(selected_index: int | None, correct_index: int) -> bool:
    return selected_index is not None and 0 <= selected_index <= 3 and selected_index == correct_index
