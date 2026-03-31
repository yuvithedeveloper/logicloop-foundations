from pydantic import BaseModel


class QuizSubmitRequest(BaseModel):
    answers: list[dict]
