from sqlalchemy.orm import Session

from app.core.exceptions import api_error
from app.models.quiz import Quiz
from app.models.submission import Submission, SubmissionStatus, SubmissionType
from app.models.user import User
from app.models.user_progress import ProgressEntityType, ProgressStatus
from app.validators.progression_rules import upsert_progress
from app.validators.quiz_rules import score_quiz


class QuizService:
    def __init__(self, db: Session):
        self.db = db

    def get(self, quiz_id: str) -> dict:
        quiz = self.db.query(Quiz).filter(Quiz.id == quiz_id).one_or_none()
        if not quiz:
            raise api_error(404, "QUIZ_NOT_FOUND", "Quiz was not found.")
        return {"id": str(quiz.id), "slug": quiz.slug, "title": quiz.title, "passing_score": quiz.passing_score, "questions": quiz.question_set.get("questions", [])}

    def submit(self, quiz_id: str, user: User, answers: list[dict]) -> dict:
        quiz = self.db.query(Quiz).filter(Quiz.id == quiz_id).one_or_none()
        if not quiz:
            raise api_error(404, "QUIZ_NOT_FOUND", "Quiz was not found.")
        score, passed, feedback = score_quiz(quiz, answers)
        submission = Submission(
            user_id=user.id,
            quiz_id=quiz.id,
            submission_type=SubmissionType.quiz,
            answer_payload={"answers": answers},
            result_status=SubmissionStatus.passed if passed else SubmissionStatus.failed,
            score=score,
            feedback_payload=feedback,
        )
        self.db.add(submission)
        self.db.flush()
        progress = upsert_progress(
            self.db,
            user.id,
            ProgressEntityType.quiz,
            quiz.id,
            ProgressStatus.completed if passed else ProgressStatus.in_progress,
            100 if passed else score,
            attempts_count=1,
            last_submission_id=submission.id,
        )
        self.db.commit()
        return {
            "submission_id": str(submission.id),
            "score": score,
            "passed": passed,
            "feedback": feedback,
            "progress": {"status": progress.status.value, "progress_percent": float(progress.progress_percent)},
            "module_completion": {"module_slug": quiz.slug.replace("quiz-", ""), "completed": passed},
        }
