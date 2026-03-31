from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.schemas.ai import DebugRequest, ExplainRequest, HintRequest
from app.services.ai_service import AIService


router = APIRouter()


@router.post("/ai/explain")
def ai_explain(payload: ExplainRequest, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return AIService(db).explain(user.id, payload.model_dump(exclude_none=True))


@router.post("/ai/hint")
def ai_hint(payload: HintRequest, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return AIService(db).hint(user.id, payload.model_dump(exclude_none=True))


@router.post("/ai/debug")
def ai_debug(payload: DebugRequest, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return AIService(db).debug(user.id, payload.model_dump(exclude_none=True))
