from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.schemas.exercise import ExerciseSubmitRequest
from app.services.exercise_service import ExerciseService


router = APIRouter()


@router.get("/exercises/{exercise_id}")
def get_exercise(exercise_id: str, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return ExerciseService(db).get(exercise_id, user.id)


@router.post("/exercises/{exercise_id}/submit")
def submit_exercise(exercise_id: str, payload: ExerciseSubmitRequest, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return ExerciseService(db).submit(exercise_id, user, payload.answer_payload)
