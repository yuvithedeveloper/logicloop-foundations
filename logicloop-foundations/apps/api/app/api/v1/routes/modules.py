from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.core.exceptions import api_error
from app.models.lesson import Lesson
from app.models.module import Module
from app.models.quiz import Quiz


router = APIRouter()


@router.get("/modules/{module_slug}")
def get_module(module_slug: str, user=Depends(get_current_user), db: Session = Depends(get_db)):
    module = db.query(Module).filter(Module.slug == module_slug).one_or_none()
    if not module:
        raise api_error(404, "MODULE_NOT_FOUND", "Module was not found.")
    lessons = db.query(Lesson).filter(Lesson.module_id == module.id).order_by(Lesson.sort_order).all()
    quiz = db.query(Quiz).filter(Quiz.module_id == module.id).one_or_none()
    return {
        "id": str(module.id),
        "slug": module.slug,
        "title": module.title,
        "description": module.description,
        "sort_order": module.sort_order,
        "lessons": [{"id": str(lesson.id), "slug": lesson.slug, "title": lesson.title, "sort_order": lesson.sort_order} for lesson in lessons],
        "quiz": {"id": str(quiz.id), "slug": quiz.slug, "title": quiz.title} if quiz else None,
    }
