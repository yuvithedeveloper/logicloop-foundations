from sqlalchemy.orm import Session

from app.core.exceptions import api_error
from app.models.course import Course
from app.models.exercise import Exercise
from app.models.lesson import Lesson
from app.models.module import Module
from app.models.user import User
from app.models.user_progress import ProgressEntityType, ProgressStatus
from app.validators.progression_rules import upsert_progress


class LessonService:
    def __init__(self, db: Session):
        self.db = db

    def get(self, slug: str, user_id) -> dict:
        lesson = self.db.query(Lesson).filter(Lesson.slug == slug).one_or_none()
        if not lesson:
            raise api_error(404, "LESSON_NOT_FOUND", "Lesson was not found.")
        module = self.db.query(Module).filter(Module.id == lesson.module_id).one()
        course = self.db.query(Course).filter(Course.id == module.course_id).one()
        exercises = self.db.query(Exercise).filter(Exercise.lesson_id == lesson.id).order_by(Exercise.sort_order).all()
        lesson_rows = self.db.query(Lesson).filter(Lesson.module_id == module.id).order_by(Lesson.sort_order).all()
        index = next((i for i, row in enumerate(lesson_rows) if row.id == lesson.id), 0)
        progress = upsert_progress(self.db, user_id, ProgressEntityType.lesson, lesson.id, ProgressStatus.in_progress, 0)
        self.db.commit()
        return {
            "id": str(lesson.id),
            "slug": lesson.slug,
            "title": lesson.title,
            "lesson_type": lesson.lesson_type.value,
            "summary": lesson.summary,
            "estimated_minutes": lesson.estimated_minutes,
            "content_body": lesson.content_body,
            "course": {"slug": course.slug, "title": course.title},
            "module": {"slug": module.slug, "title": module.title},
            "exercises": [{"id": str(ex.id), "slug": ex.slug, "title": ex.title, "exercise_type": ex.exercise_type.value} for ex in exercises],
            "navigation": {
                "previous_lesson_slug": lesson_rows[index - 1].slug if index > 0 else None,
                "next_lesson_slug": lesson_rows[index + 1].slug if index < len(lesson_rows) - 1 else None,
            },
            "progress": {"status": progress.status.value, "progress_percent": float(progress.progress_percent)},
        }

    def start(self, slug: str, user_id) -> dict:
        lesson = self.db.query(Lesson).filter(Lesson.slug == slug).one_or_none()
        if not lesson:
            raise api_error(404, "LESSON_NOT_FOUND", "Lesson was not found.")
        progress = upsert_progress(self.db, user_id, ProgressEntityType.lesson, lesson.id, ProgressStatus.in_progress, 0)
        self.db.commit()
        return {"entity_type": "lesson", "entity_id": str(lesson.id), "status": progress.status.value, "progress_percent": float(progress.progress_percent)}

    def complete(self, slug: str, user: User, time_spent_seconds: int) -> dict:
        lesson = self.db.query(Lesson).filter(Lesson.slug == slug).one_or_none()
        if not lesson:
            raise api_error(404, "LESSON_NOT_FOUND", "Lesson was not found.")
        progress = upsert_progress(self.db, user.id, ProgressEntityType.lesson, lesson.id, ProgressStatus.completed, 100)
        self.db.commit()
        return {"entity_type": "lesson", "entity_id": str(lesson.id), "status": progress.status.value, "progress_percent": 100}
