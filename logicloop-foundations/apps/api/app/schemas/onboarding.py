from pydantic import BaseModel, Field


class OnboardingRequest(BaseModel):
    experience_level: str
    goal_role: str = Field(min_length=2, max_length=100)
    weekly_hours: int = Field(ge=1, le=20)
