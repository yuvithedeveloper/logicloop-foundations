import enum
import uuid

from sqlalchemy import Enum, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseModel
from app.models.learning_path import PublishStatus


class ExerciseType(str, enum.Enum):
    mcq = "mcq"
    logic_trace = "logic_trace"
    code_reading = "code_reading"
    code_writing = "code_writing"
    short_answer = "short_answer"


class ValidationType(str, enum.Enum):
    rule_based = "rule_based"
    test_based = "test_based"
    manual = "manual"
    ai_assisted = "ai_assisted"


class Exercise(BaseModel):
    __tablename__ = "exercises"
    __table_args__ = (UniqueConstraint("lesson_id", "sort_order"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    lesson_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("lessons.id"), nullable=False)
    module_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("modules.id"), nullable=False)
    slug: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    title: Mapped[str] = mapped_column(String, nullable=False)
    exercise_type: Mapped[ExerciseType] = mapped_column(Enum(ExerciseType), nullable=False)
    prompt_body: Mapped[dict] = mapped_column(JSONB, nullable=False)
    starter_code: Mapped[str | None] = mapped_column(Text, nullable=True)
    solution_code: Mapped[str | None] = mapped_column(Text, nullable=True)
    validation_type: Mapped[ValidationType] = mapped_column(Enum(ValidationType), nullable=False)
    validation_config: Mapped[dict] = mapped_column(JSONB, nullable=False)
    difficulty: Mapped[str] = mapped_column(String, nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[PublishStatus] = mapped_column(Enum(PublishStatus), default=PublishStatus.published, nullable=False)
