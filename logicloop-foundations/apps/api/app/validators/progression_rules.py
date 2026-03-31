from sqlalchemy.orm import Session

from app.models.course import Course
from app.models.lesson import Lesson
from app.models.module import Module
from app.models.user_progress import ProgressEntityType, ProgressStatus, UserProgress


def upsert_progress(
    db: Session,
    user_id,
    entity_type: ProgressEntityType,
    entity_id,
    status: ProgressStatus,
    progress_percent: float,
    attempts_count: int | None = None,
    last_submission_id=None,
):
    progress = (
        db.query(UserProgress)
        .filter(UserProgress.user_id == user_id, UserProgress.entity_type == entity_type, UserProgress.entity_id == entity_id)
        .one_or_none()
    )
    if not progress:
        progress = UserProgress(user_id=user_id, entity_type=entity_type, entity_id=entity_id)
        db.add(progress)
    progress.status = status
    progress.progress_percent = progress_percent
    if attempts_count is not None:
        progress.attempts_count = attempts_count
    if last_submission_id is not None:
        progress.last_submission_id = last_submission_id
    db.flush()
    return progress


def compute_overview(db: Session, user_id, track_slug: str = "full-stack-foundations") -> dict:
    course_rows = db.query(Course).order_by(Course.sort_order).all()
    courses = []
    for course in course_rows:
        module_ids = [row.id for row in db.query(Module).filter(Module.course_id == course.id).all()]
        lesson_ids = [row.id for row in db.query(Lesson).filter(Lesson.module_id.in_(module_ids)).all()] if module_ids else []
        completed_lessons = 0
        if lesson_ids:
            completed_lessons = (
                db.query(UserProgress)
                .filter(
                    UserProgress.user_id == user_id,
                    UserProgress.entity_type == ProgressEntityType.lesson,
                    UserProgress.entity_id.in_(lesson_ids),
                    UserProgress.status == ProgressStatus.completed,
                )
                .count()
            )
        progress_percent = round((completed_lessons / len(lesson_ids)) * 100, 2) if lesson_ids else 0
        courses.append(
            {
                "slug": course.slug,
                "title": course.title,
                "status": "completed" if progress_percent == 100 and lesson_ids else "in_progress",
                "progress_percent": progress_percent,
            }
        )
    current_lesson = db.query(Lesson).order_by(Lesson.created_at.asc()).first()
    current_target = None
    if current_lesson:
        current_module = db.query(Module).filter(Module.id == current_lesson.module_id).one()
        current_course = db.query(Course).filter(Course.id == current_module.course_id).one()
        current_target = {
            "entity_type": "lesson",
            "slug": current_lesson.slug,
            "title": current_lesson.title,
            "route": f"/learn/full-stack-foundations/{current_course.slug}/{current_module.slug}/{current_lesson.slug}",
        }
    return {
        "track": {
            "slug": track_slug,
            "title": "Full Stack Foundations",
            "status": "in_progress",
            "progress_percent": round(sum(c["progress_percent"] for c in courses) / len(courses), 2) if courses else 0,
        },
        "current_target": current_target,
        "courses": courses,
    }
