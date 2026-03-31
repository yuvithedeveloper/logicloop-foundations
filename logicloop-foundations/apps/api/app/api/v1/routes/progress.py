from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.core.exceptions import api_error
from app.services.progress_service import ProgressService


router = APIRouter()


@router.get("/progress/overview")
def get_progress_overview(user=Depends(get_current_user), db: Session = Depends(get_db)):
    return ProgressService(db).overview(user.id)


@router.get("/progress/resume")
def get_progress_resume(user=Depends(get_current_user), db: Session = Depends(get_db)):
    resume = ProgressService(db).resume(user.id)
    if not resume:
        raise api_error(404, "NO_ACTIVE_PROGRESS", "No active progress was found.")
    return resume
