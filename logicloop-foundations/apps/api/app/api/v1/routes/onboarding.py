from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.schemas.onboarding import OnboardingRequest
from app.services.onboarding_service import OnboardingService


router = APIRouter()


@router.post("/onboarding")
def complete_onboarding(payload: OnboardingRequest, user=Depends(get_current_user), db: Session = Depends(get_db)):
    result = OnboardingService(db).complete(user, payload.experience_level, payload.goal_role, payload.weekly_hours)
    return {
        "user": {
            "id": str(result["user"].id),
            "experience_level": result["user"].experience_level.value,
            "goal_role": result["user"].goal_role,
            "weekly_hours": result["user"].weekly_hours,
            "onboarding_completed": result["user"].onboarding_completed,
        },
        "enrollment": {
            "track_slug": result["track"].slug,
            "enrollment_status": result["enrollment"].enrollment_status.value,
            "recommended": result["enrollment"].recommended,
        },
    }
