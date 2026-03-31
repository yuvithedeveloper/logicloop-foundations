from datetime import datetime
from pydantic import BaseModel, Field


class LessonStartRequest(BaseModel):
    started_at: datetime | None = None


class LessonCompleteRequest(BaseModel):
    time_spent_seconds: int = Field(ge=30)
