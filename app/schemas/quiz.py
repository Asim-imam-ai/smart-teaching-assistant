from typing import List
from git import Optional
from pydantic import BaseModel


class QuizRequest(BaseModel):
    topic:str
    num_questions:Optional[int]=3

class QuizAnswerRequest(BaseModel):
    quiz_id:str
    answers:List[str]