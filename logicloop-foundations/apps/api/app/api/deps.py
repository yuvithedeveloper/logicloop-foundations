from typing import Annotated

from fastapi import Depends, Header, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.exceptions import api_error
from app.core.security import decode_supabase_token
from app.models.user import User


DbSession = Annotated[Session, Depends(get_db)]


def get_current_user(authorization: Annotated[str | None, Header()] = None, db: DbSession = Depends(get_db)) -> User:
    if not authorization or not authorization.startswith("Bearer "):
        raise api_error(status.HTTP_401_UNAUTHORIZED, "UNAUTHORIZED", "Missing bearer token.")
    token = authorization.split(" ", 1)[1]
    payload = decode_supabase_token(token)
    supabase_user_id = payload.get("sub")
    if not supabase_user_id:
        raise api_error(status.HTTP_401_UNAUTHORIZED, "INVALID_SUPABASE_TOKEN", "Token subject is missing.")
    user = db.query(User).filter(User.supabase_user_id == supabase_user_id).one_or_none()
    if not user:
        raise api_error(status.HTTP_404_NOT_FOUND, "USER_NOT_FOUND", "No local user exists for this token.")
    return user
