from app.db.models.question import Question
from app.db.models.answer_key import AnswerKey

def question_view(question: Question, key: AnswerKey | None = None, reveal: bool = False) -> dict:
    data = {"id": question.id, "kind": question.kind, "position": question.position,
            "question": question.prompt, "options": question.options, "topic": question.topic}
    if reveal and key:
        data.update({"correct_index": key.correct_index, "model_answer": key.model_answer,
                     "explanation": key.explanation, "marking_points": key.marking_points})
    return data
