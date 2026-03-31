from sqlalchemy.orm import Session

from app.models.ai_session import AISession, AISessionType


class AIService:
    def __init__(self, db: Session):
        self.db = db

    def explain(self, user_id, payload: dict) -> dict:
        answer = {
            "summary": "A variable is a named place where your program stores a value.",
            "bullets": ["Think of it like a labeled box.", "The value inside can change over time."],
            "next_step": "Try the related exercise next.",
        }
        session = AISession(user_id=user_id, session_type=AISessionType.explain, user_message=payload["question"], prompt_context=payload, response_payload=answer)
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        return {"session_id": str(session.id), "answer": answer}

    def hint(self, user_id, payload: dict) -> dict:
        answer = {"hint_level": payload["hint_level"], "hint": "Break the problem into one small state change at a time."}
        session = AISession(user_id=user_id, session_type=AISessionType.hint, user_message=payload["question"], prompt_context=payload, response_payload=answer)
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        return {"session_id": str(session.id), "answer": answer}

    def debug(self, user_id, payload: dict) -> dict:
        answer = {
            "diagnosis": "Start by checking the condition or missing required field that triggers the failing path.",
            "next_checks": ["Inspect your latest change", "Verify required input fields exist"],
        }
        session = AISession(user_id=user_id, session_type=AISessionType.debug, user_message=payload["question"], prompt_context=payload, response_payload=answer)
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        return {"session_id": str(session.id), "answer": answer}
