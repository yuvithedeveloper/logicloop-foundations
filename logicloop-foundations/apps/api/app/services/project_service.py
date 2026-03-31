from sqlalchemy.orm import Session

from app.core.exceptions import api_error
from app.models.project import Project, ProjectStep
from app.models.submission import Submission, SubmissionStatus, SubmissionType
from app.models.user import User
from app.models.user_progress import ProgressEntityType, ProgressStatus, UserProgress
from app.validators.progression_rules import upsert_progress
from app.validators.project_rules import validate_project_submission


class ProjectService:
    def __init__(self, db: Session):
        self.db = db

    def get_project(self, project_slug: str, user_id) -> dict:
        project = self.db.query(Project).filter(Project.slug == project_slug).one_or_none()
        if not project:
            raise api_error(404, "PROJECT_NOT_FOUND", "Project was not found.")
        steps = self.db.query(ProjectStep).filter(ProjectStep.project_id == project.id).order_by(ProjectStep.sort_order).all()
        step_items = []
        previous_completed = True
        for step in steps:
            progress = (
                self.db.query(UserProgress)
                .filter_by(user_id=user_id, entity_type=ProgressEntityType.project_step, entity_id=step.id)
                .one_or_none()
            )
            is_unlocked = previous_completed
            previous_completed = bool(progress and progress.status == ProgressStatus.completed)
            step_items.append(
                {
                    "id": str(step.id),
                    "slug": step.slug,
                    "title": step.title,
                    "sort_order": step.sort_order,
                    "is_unlocked": is_unlocked,
                    "progress_status": progress.status.value if progress else "not_started",
                }
            )
        return {
            "id": str(project.id),
            "slug": project.slug,
            "title": project.title,
            "project_type": project.project_type.value,
            "description": project.description,
            "goal": project.goal,
            "portfolio_outcome": project.portfolio_outcome,
            "steps": step_items,
        }

    def get_step(self, project_slug: str, step_slug: str, user_id) -> dict:
        project = self.db.query(Project).filter(Project.slug == project_slug).one_or_none()
        step = self.db.query(ProjectStep).filter(ProjectStep.slug == step_slug).one_or_none()
        if not project or not step or step.project_id != project.id:
            raise api_error(404, "PROJECT_STEP_NOT_FOUND", "Project step was not found.")
        steps = self.db.query(ProjectStep).filter(ProjectStep.project_id == project.id).order_by(ProjectStep.sort_order).all()
        step_index = next((idx for idx, item in enumerate(steps) if item.id == step.id), None)
        if step_index is None:
            raise api_error(404, "PROJECT_STEP_NOT_FOUND", "Project step was not found.")
        if step_index > 0:
            prev_step = steps[step_index - 1]
            prev_progress = (
                self.db.query(UserProgress)
                .filter_by(user_id=user_id, entity_type=ProgressEntityType.project_step, entity_id=prev_step.id)
                .one_or_none()
            )
            if not prev_progress or prev_progress.status != ProgressStatus.completed:
                raise api_error(403, "STEP_LOCKED", "This project step is still locked.")
        return {
            "id": str(step.id),
            "slug": step.slug,
            "title": step.title,
            "description": step.description,
            "step_type": step.step_type.value,
            "instruction_body": step.instruction_body,
            "validation_type": step.validation_type.value,
            "hint_config": step.hint_config,
            "is_unlocked": True,
            "submission_status": "in_progress",
        }

    def submit_step(self, project_slug: str, step_slug: str, user: User, payload: dict) -> dict:
        project = self.db.query(Project).filter(Project.slug == project_slug).one_or_none()
        step = self.db.query(ProjectStep).filter(ProjectStep.slug == step_slug).one_or_none()
        if not project or not step or step.project_id != project.id:
            raise api_error(404, "PROJECT_STEP_NOT_FOUND", "Project step was not found.")
        passed, feedback = validate_project_submission(step.validation_config, payload)
        submission = Submission(
            user_id=user.id,
            project_step_id=step.id,
            submission_type=SubmissionType.project_step,
            answer_payload=payload,
            result_status=SubmissionStatus.passed if passed else SubmissionStatus.failed,
            feedback_payload=feedback,
            score=100 if passed else 0,
        )
        self.db.add(submission)
        self.db.flush()
        progress = upsert_progress(
            self.db,
            user.id,
            ProgressEntityType.project_step,
            step.id,
            ProgressStatus.completed if passed else ProgressStatus.in_progress,
            100 if passed else 0,
            attempts_count=1,
            last_submission_id=submission.id,
        )
        self.db.commit()
        next_step = (
            self.db.query(ProjectStep)
            .filter(ProjectStep.project_id == project.id, ProjectStep.sort_order == step.sort_order + 1)
            .one_or_none()
        )
        return {
            "submission_id": str(submission.id),
            "result_status": submission.result_status.value,
            "feedback": feedback,
            "step_progress": {"status": progress.status.value, "progress_percent": float(progress.progress_percent)},
            "next_step": {"slug": next_step.slug, "unlocked": bool(passed and next_step)} if next_step else None,
            "project_progress_percent": float(progress.progress_percent),
        }

    def submit_final(self, project_slug: str, user: User, payload: dict) -> dict:
        project = self.db.query(Project).filter(Project.slug == project_slug).one_or_none()
        if not project:
            raise api_error(404, "PROJECT_NOT_FOUND", "Project was not found.")
        steps = self.db.query(ProjectStep).filter(ProjectStep.project_id == project.id, ProjectStep.required_for_completion.is_(True)).all()
        for step in steps:
            progress = (
                self.db.query(UserProgress)
                .filter_by(user_id=user.id, entity_type=ProgressEntityType.project_step, entity_id=step.id)
                .one_or_none()
            )
            if not progress or progress.status != ProgressStatus.completed:
                raise api_error(400, "REQUIRED_STEPS_INCOMPLETE", "Complete all required steps before final submission.")
        reflection = payload.get("reflection", "")
        if len(reflection) < 150:
            raise api_error(422, "VALIDATION_ERROR", "Reflection must be at least 150 characters.")
        progress = upsert_progress(self.db, user.id, ProgressEntityType.project, project.id, ProgressStatus.completed, 100)
        self.db.commit()
        return {
            "submission_id": None,
            "result_status": "passed",
            "project_status": progress.status.value,
            "course_completion_awarded": True,
            "track_completion_awarded": False,
        }
