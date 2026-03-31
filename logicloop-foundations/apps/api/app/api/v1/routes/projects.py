from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.schemas.project import ProjectFinalSubmitRequest, ProjectStepSubmitRequest
from app.services.project_service import ProjectService


router = APIRouter()


@router.get("/projects/{project_slug}")
def get_project(project_slug: str, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return ProjectService(db).get_project(project_slug, user.id)


@router.get("/projects/{project_slug}/steps/{step_slug}")
def get_project_step(project_slug: str, step_slug: str, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return ProjectService(db).get_step(project_slug, step_slug, user.id)


@router.post("/projects/{project_slug}/steps/{step_slug}/submit")
def submit_project_step(project_slug: str, step_slug: str, payload: ProjectStepSubmitRequest, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return ProjectService(db).submit_step(project_slug, step_slug, user, payload.answer_payload)


@router.post("/projects/{project_slug}/submit-final")
def submit_project_final(project_slug: str, payload: ProjectFinalSubmitRequest, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return ProjectService(db).submit_final(project_slug, user, payload.answer_payload)
