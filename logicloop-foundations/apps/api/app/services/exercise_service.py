from sqlalchemy.orm import Session

from app.core.exceptions import api_error
from app.models.exercise import Exercise
from app.models.submission import Submission, SubmissionStatus, SubmissionType
from app.models.user import User
from app.models.user_progress import ProgressEntityType, ProgressStatus
from app.validators.exercise_rules import validate_exercise_submission
from app.validators.progression_rules import upsert_progress


class ExerciseService:
    def __init__(self, db: Session):
        self.db = db

    def get(self, exercise_id: str, user_id) -> dict:
        exercise = self.db.query(Exercise).filter(Exercise.id == exercise_id).one_or_none()
        if not exercise:
            raise api_error(404, "EXERCISE_NOT_FOUND", "Exercise was not found.")
        progress = upsert_progress(self.db, user_id, ProgressEntityType.exercise, exercise.id, ProgressStatus.in_progress, 0)
        self.db.commit()
        return {
            "id": str(exercise.id),
            "slug": exercise.slug,
            "title": exercise.title,
            "exercise_type": exercise.exercise_type.value,
            "difficulty": exercise.difficulty,
            "prompt_body": exercise.prompt_body,
            "starter_code": exercise.starter_code,
            "validation_type": exercise.validation_type.value,
            "progress": {"status": progress.status.value, "attempts_count": progress.attempts_count},
        }

    def submit(self, exercise_id: str, user: User, answer_payload: dict) -> dict:
        exercise = self.db.query(Exercise).filter(Exercise.id == exercise_id).one_or_none()
        if not exercise:
            raise api_error(404, "EXERCISE_NOT_FOUND", "Exercise was not found.")
        passed, score, feedback = validate_exercise_submission(exercise, answer_payload)
        submission = Submission(
            user_id=user.id,
            exercise_id=exercise.id,
            submission_type=SubmissionType.exercise,
            answer_payload=answer_payload,
            result_status=SubmissionStatus.passed if passed else SubmissionStatus.failed,
            score=score,
            feedback_payload=feedback,
        )
        self.db.add(submission)
        self.db.flush()
        progress = upsert_progress(
            self.db,
            user.id,
            ProgressEntityType.exercise,
            exercise.id,
            ProgressStatus.completed if passed else ProgressStatus.in_progress,
            100 if passed else 0,
            attempts_count=1,
            last_submission_id=submission.id,
        )
        self.db.commit()
        return {
            "submission_id": str(submission.id),
            "result_status": submission.result_status.value,
            "score": submission.score,
            "feedback": feedback,
            "progress": {"status": progress.status.value, "progress_percent": float(progress.progress_percent), "attempts_count": progress.attempts_count},
        }
