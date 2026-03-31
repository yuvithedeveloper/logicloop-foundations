from pydantic import BaseModel


class ExerciseSubmitRequest(BaseModel):
    answer_payload: dict
