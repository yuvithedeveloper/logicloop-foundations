from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.core.exceptions import api_error
from app.models.course import Course
from app.models.module import Module
from app.models.project import Project


router = APIRouter()


@router.get("/courses/{course_slug}")
def get_course(course_slug: str, user=Depends(get_current_user), db: Session = Depends(get_db)):
    course = db.query(Course).filter(Course.slug == course_slug).one_or_none()
    if not course:
        raise api_error(404, "COURSE_NOT_FOUND", "Course was not found.")
    modules = db.query(Module).filter(Module.course_id == course.id).order_by(Module.sort_order).all()
    project = db.query(Project).filter(Project.course_id == course.id).one_or_none()
    return {
        "id": str(course.id),
        "slug": course.slug,
        "title": course.title,
        "description": course.description,
        "sort_order": course.sort_order,
        "modules": [{"id": str(module.id), "slug": module.slug, "title": module.title, "sort_order": module.sort_order} for module in modules],
        "project": {"slug": project.slug, "title": project.title, "project_type": project.project_type.value} if project else None,
    }
