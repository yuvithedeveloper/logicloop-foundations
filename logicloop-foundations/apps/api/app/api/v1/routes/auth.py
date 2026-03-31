from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.schemas.auth import AuthSyncRequest
from app.services.auth_service import AuthService


router = APIRouter()


@router.post("/sync")
def sync_auth(payload: AuthSyncRequest, db: Session = Depends(get_db)):
    user = AuthService(db).sync_user(payload.supabase_user_id, payload.email, payload.full_name)
    return {"user": {"id": str(user.id), "email": user.email, "full_name": user.full_name, "role": user.role.value, "onboarding_completed": user.onboarding_completed}}


@router.get("/me")
def get_me(user=Depends(get_current_user)):
    return {
        "id": str(user.id),
        "email": user.email,
        "full_name": user.full_name,
        "role": user.role.value,
        "experience_level": user.experience_level.value if user.experience_level else None,
        "goal_role": user.goal_role,
        "weekly_hours": user.weekly_hours,
        "onboarding_completed": user.onboarding_completed,
    }
