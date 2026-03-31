import enum
import uuid

from sqlalchemy import Boolean, Enum, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseModel


class EnrollmentStatus(str, enum.Enum):
    active = "active"
    completed = "completed"
    paused = "paused"


class UserTrackEnrollment(BaseModel):
    __tablename__ = "user_track_enrollments"
    __table_args__ = (UniqueConstraint("user_id", "track_id"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    track_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("tracks.id"), nullable=False)
    enrollment_status: Mapped[EnrollmentStatus] = mapped_column(Enum(EnrollmentStatus), default=EnrollmentStatus.active)
    recommended: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
