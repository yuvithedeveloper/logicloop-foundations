from pydantic import BaseModel, Field


class ExplainRequest(BaseModel):
    lesson_slug: str | None = None
    exercise_id: str | None = None
    project_step_id: str | None = None
    question: str = Field(min_length=5, max_length=1000)


class HintRequest(BaseModel):
    lesson_slug: str | None = None
    exercise_id: str | None = None
    project_step_id: str | None = None
    hint_level: int = Field(ge=1, le=3)
    question: str = Field(min_length=2, max_length=1000)
    current_attempt: dict | None = None


class DebugRequest(BaseModel):
    lesson_slug: str | None = None
    exercise_id: str | None = None
    project_step_id: str | None = None
    question: str = Field(min_length=5, max_length=1000)
    error_context: dict | None = None
