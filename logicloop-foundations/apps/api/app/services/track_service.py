from sqlalchemy.orm import Session

from app.core.exceptions import api_error
from app.models.course import Course
from app.models.lesson import Lesson
from app.models.module import Module
from app.models.project import Project
from app.models.quiz import Quiz
from app.models.track import Track


class TrackService:
    def __init__(self, db: Session):
        self.db = db

    def list_tracks(self):
        return self.db.query(Track).order_by(Track.sort_order).all()

    def get_track_tree(self, slug: str) -> dict:
        track = self.db.query(Track).filter(Track.slug == slug).one_or_none()
        if not track:
            raise api_error(404, "TRACK_NOT_FOUND", "Track was not found.")
        courses = []
        for course in self.db.query(Course).filter(Course.track_id == track.id).order_by(Course.sort_order):
            modules = []
            for module in self.db.query(Module).filter(Module.course_id == course.id).order_by(Module.sort_order):
                lessons = self.db.query(Lesson).filter(Lesson.module_id == module.id).order_by(Lesson.sort_order).all()
                quiz = self.db.query(Quiz).filter(Quiz.module_id == module.id).one_or_none()
                modules.append(
                    {
                        "id": str(module.id),
                        "slug": module.slug,
                        "title": module.title,
                        "sort_order": module.sort_order,
                        "lessons": [{"id": str(lesson.id), "slug": lesson.slug, "title": lesson.title, "sort_order": lesson.sort_order} for lesson in lessons],
                        "quiz": {"id": str(quiz.id), "slug": quiz.slug, "title": quiz.title} if quiz else None,
                    }
                )
            project = self.db.query(Project).filter(Project.course_id == course.id).one_or_none()
            courses.append(
                {
                    "id": str(course.id),
                    "slug": course.slug,
                    "title": course.title,
                    "sort_order": course.sort_order,
                    "modules": modules,
                    "project": {"id": str(project.id), "slug": project.slug, "title": project.title, "project_type": project.project_type.value} if project else None,
                }
            )
        return {"id": str(track.id), "slug": track.slug, "title": track.title, "description": track.description, "courses": courses}
