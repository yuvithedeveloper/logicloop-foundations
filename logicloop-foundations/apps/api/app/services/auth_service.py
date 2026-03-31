from sqlalchemy.orm import Session

from app.models.user import User


class AuthService:
    def __init__(self, db: Session):
        self.db = db

    def sync_user(self, supabase_user_id, email: str, full_name: str) -> User:
        user = self.db.query(User).filter(User.supabase_user_id == supabase_user_id).one_or_none()
        if not user:
            user = User(supabase_user_id=supabase_user_id, email=email, full_name=full_name)
            self.db.add(user)
        else:
            user.email = email
            user.full_name = full_name
        self.db.commit()
        self.db.refresh(user)
        return user
