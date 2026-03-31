import enum
import uuid

from sqlalchemy import Enum, ForeignKey, Integer, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseModel


class SubmissionType(str, enum.Enum):
    exercise = "exercise"
    quiz = "quiz"
    project_step = "project_step"
    project_final = "project_final"


class SubmissionStatus(str, enum.Enum):
    pending = "pending"
    passed = "passed"
    failed = "failed"
    needs_review = "needs_review"


class Submission(BaseModel):
    __tablename__ = "submissions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    exercise_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("exercises.id"), nullable=True)
    quiz_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("quizzes.id"), nullable=True)
    project_step_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("project_steps.id"), nullable=True
    )
    submission_type: Mapped[SubmissionType] = mapped_column(Enum(SubmissionType), nullable=False)
    answer_payload: Mapped[dict] = mapped_column(JSONB, nullable=False)
    result_status: Mapped[SubmissionStatus] = mapped_column(Enum(SubmissionStatus), nullable=False)
    score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    feedback_payload: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
