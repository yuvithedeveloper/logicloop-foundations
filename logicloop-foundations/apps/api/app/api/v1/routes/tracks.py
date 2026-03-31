from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.services.track_service import TrackService


router = APIRouter()


@router.get("/tracks")
def list_tracks(user=Depends(get_current_user), db: Session = Depends(get_db)):
    tracks = TrackService(db).list_tracks()
    return {"items": [{"id": str(track.id), "slug": track.slug, "title": track.title, "description": track.description, "difficulty_level": track.difficulty_level, "estimated_hours": track.estimated_hours} for track in tracks]}


@router.get("/tracks/{track_slug}")
def get_track(track_slug: str, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return TrackService(db).get_track_tree(track_slug)
