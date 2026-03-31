from sqlalchemy.orm import Session

from app.validators.progression_rules import compute_overview


class ProgressService:
    def __init__(self, db: Session):
        self.db = db

    def overview(self, user_id):
        return compute_overview(self.db, user_id)

    def resume(self, user_id):
        overview = compute_overview(self.db, user_id)
        current = overview.get("current_target")
        if not current:
            return None
        return {"entity_type": current["entity_type"], "route": current["route"]}
