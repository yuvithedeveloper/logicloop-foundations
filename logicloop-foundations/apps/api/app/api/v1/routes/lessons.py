from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.schemas.lesson import LessonCompleteRequest, LessonStartRequest
from app.services.lesson_service import LessonService


router = APIRouter()


@router.get("/lessons/{lesson_slug}")
def get_lesson(lesson_slug: str, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return LessonService(db).get(lesson_slug, user.id)


@router.post("/lessons/{lesson_slug}/start")
def start_lesson(lesson_slug: str, payload: LessonStartRequest, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return LessonService(db).start(lesson_slug, user.id)


@router.post("/lessons/{lesson_slug}/complete")
def complete_lesson(lesson_slug: str, payload: LessonCompleteRequest, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return LessonService(db).complete(lesson_slug, user, payload.time_spent_seconds)
