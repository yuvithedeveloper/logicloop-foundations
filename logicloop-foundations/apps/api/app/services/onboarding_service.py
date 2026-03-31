from sqlalchemy.orm import Session

from app.core.exceptions import api_error
from app.models.track import Track
from app.models.user import ExperienceLevel, User
from app.models.user_track_enrollment import UserTrackEnrollment


class OnboardingService:
    def __init__(self, db: Session):
        self.db = db

    def complete(self, user: User, experience_level: str, goal_role: str, weekly_hours: int) -> dict:
        if user.onboarding_completed:
            raise api_error(409, "ALREADY_ONBOARDED", "User has already completed onboarding.")
        track = self.db.query(Track).filter(Track.slug == "full-stack-foundations").one()
        user.experience_level = ExperienceLevel(experience_level)
        user.goal_role = goal_role
        user.weekly_hours = weekly_hours
        user.onboarding_completed = True
        enrollment = UserTrackEnrollment(user_id=user.id, track_id=track.id)
        self.db.add(enrollment)
        self.db.commit()
        return {"user": user, "enrollment": enrollment, "track": track}
