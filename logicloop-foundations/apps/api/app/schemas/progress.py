from pydantic import BaseModel


class ProgressOverview(BaseModel):
    track: dict
    current_target: dict | None
    courses: list[dict]
