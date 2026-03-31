from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.schemas.quiz import QuizSubmitRequest
from app.services.quiz_service import QuizService


router = APIRouter()


@router.get("/quizzes/{quiz_id}")
def get_quiz(quiz_id: str, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return QuizService(db).get(quiz_id)


@router.post("/quizzes/{quiz_id}/submit")
def submit_quiz(quiz_id: str, payload: QuizSubmitRequest, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return QuizService(db).submit(quiz_id, user, payload.answers)
