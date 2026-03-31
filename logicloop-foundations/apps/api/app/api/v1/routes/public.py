from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models.course import Course
from app.models.track import Track


router = APIRouter()


@router.get("/track-preview")
def track_preview(db: Session = Depends(get_db)):
    track = db.query(Track).filter(Track.slug == "full-stack-foundations").one_or_none()
    courses = db.query(Course).order_by(Course.sort_order).limit(2).all()
    return {
        "track": {
            "slug": track.slug if track else "full-stack-foundations",
            "title": track.title if track else "Full Stack Foundations",
            "description": track.description if track else "Go from logic basics to a real full stack project.",
            "estimated_hours": track.estimated_hours if track else 80,
        },
        "courses": [{"slug": course.slug, "title": course.title} for course in courses],
    }
