import enum
import uuid

from sqlalchemy import Enum, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseModel
from app.models.learning_path import PublishStatus
from app.models.exercise import ValidationType


class ProjectType(str, enum.Enum):
    mini_project = "mini_project"
    capstone = "capstone"


class ProjectStepType(str, enum.Enum):
    setup = "setup"
    planning = "planning"
    ui = "ui"
    api = "api"
    database = "database"
    integration = "integration"
    validation = "validation"
    reflection = "reflection"
    deployment = "deployment"


class Project(BaseModel):
    __tablename__ = "projects"
    __table_args__ = (UniqueConstraint("course_id", "project_type"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    track_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("tracks.id"), nullable=False)
    course_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("courses.id"), nullable=False)
    slug: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    title: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    goal: Mapped[str] = mapped_column(Text, nullable=False)
    project_type: Mapped[ProjectType] = mapped_column(Enum(ProjectType), nullable=False)
    portfolio_outcome: Mapped[str] = mapped_column(Text, nullable=False)
    estimated_hours: Mapped[int] = mapped_column(Integer, nullable=False)
    difficulty: Mapped[str] = mapped_column(String, nullable=False)
    starter_repo_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    template_config: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[PublishStatus] = mapped_column(Enum(PublishStatus), default=PublishStatus.published, nullable=False)


class ProjectStep(BaseModel):
    __tablename__ = "project_steps"
    __table_args__ = (UniqueConstraint("project_id", "sort_order"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=False)
    slug: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    title: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    step_type: Mapped[ProjectStepType] = mapped_column(Enum(ProjectStepType), nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False)
    instruction_body: Mapped[dict] = mapped_column(JSONB, nullable=False)
    hint_config: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    validation_type: Mapped[ValidationType] = mapped_column(Enum(ValidationType), nullable=False)
    validation_config: Mapped[dict] = mapped_column(JSONB, nullable=False)
    required_for_completion: Mapped[bool] = mapped_column(default=True, nullable=False)
    unlock_after_step_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("project_steps.id"), nullable=True)
