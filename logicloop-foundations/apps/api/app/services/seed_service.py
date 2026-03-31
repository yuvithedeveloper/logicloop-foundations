import json
from pathlib import Path

from sqlalchemy.orm import Session

from app.models.course import Course
from app.models.exercise import Exercise, ExerciseType, ValidationType
from app.models.learning_path import LearningPath
from app.models.lesson import Lesson, LessonType
from app.models.module import Module
from app.models.project import Project, ProjectStep, ProjectStepType, ProjectType
from app.models.quiz import Quiz
from app.models.track import Track


class SeedService:
    def __init__(self, db: Session):
        self.db = db

    def seed_curriculum(self) -> None:
        base_path = Path(__file__).resolve().parents[1] / "seeds" / "curriculum"
        track_payload = json.loads((base_path / "track.json").read_text())

        learning_path = self.db.query(LearningPath).filter_by(slug=track_payload["learning_path"]["slug"]).one_or_none()
        if not learning_path:
            learning_path = LearningPath(**track_payload["learning_path"])
            self.db.add(learning_path)
            self.db.flush()

        track_data = dict(track_payload["track"])
        track = self.db.query(Track).filter_by(slug=track_data["slug"]).one_or_none()
        if not track:
            track = Track(learning_path_id=learning_path.id, **track_data)
            self.db.add(track)
            self.db.flush()

        for course_file in sorted((base_path / "courses").glob("*.json")):
            payload = json.loads(course_file.read_text())
            self._seed_course(track.id, payload)

        self.db.commit()

    def _seed_course(self, track_id, payload: dict) -> None:
        course_data = payload["course"]
        course = self.db.query(Course).filter_by(slug=course_data["slug"]).one_or_none()
        if not course:
            course = Course(track_id=track_id, **course_data)
            self.db.add(course)
            self.db.flush()

        for module_payload in payload.get("modules", []):
            module_data = {k: module_payload[k] for k in ["slug", "title", "description", "sort_order", "learning_objectives"]}
            module = self.db.query(Module).filter_by(slug=module_data["slug"]).one_or_none()
            if not module:
                module = Module(course_id=course.id, **module_data)
                self.db.add(module)
                self.db.flush()
            for lesson_payload in module_payload.get("lessons", []):
                lesson = self.db.query(Lesson).filter_by(slug=lesson_payload["slug"]).one_or_none()
                if not lesson:
                    lesson = Lesson(
                        module_id=module.id,
                        slug=lesson_payload["slug"],
                        title=lesson_payload["title"],
                        lesson_type=LessonType(lesson_payload["lesson_type"]),
                        sort_order=lesson_payload["sort_order"],
                        estimated_minutes=lesson_payload["estimated_minutes"],
                        summary=lesson_payload["summary"],
                        content_body=lesson_payload["content_body"],
                    )
                    self.db.add(lesson)
                    self.db.flush()
                for exercise_payload in lesson_payload.get("exercises", []):
                    exercise = self.db.query(Exercise).filter_by(slug=exercise_payload["slug"]).one_or_none()
                    if not exercise:
                        exercise = Exercise(
                            lesson_id=lesson.id,
                            module_id=module.id,
                            slug=exercise_payload["slug"],
                            title=exercise_payload["title"],
                            exercise_type=ExerciseType(exercise_payload["exercise_type"]),
                            difficulty=exercise_payload["difficulty"],
                            sort_order=exercise_payload["sort_order"],
                            prompt_body=exercise_payload["prompt_body"],
                            validation_type=ValidationType(exercise_payload["validation_type"]),
                            validation_config=exercise_payload["validation_config"],
                            starter_code=exercise_payload.get("starter_code"),
                            solution_code=exercise_payload.get("solution_code"),
                        )
                        self.db.add(exercise)
                        self.db.flush()
            quiz_payload = module_payload.get("quiz")
            if quiz_payload:
                quiz = self.db.query(Quiz).filter_by(slug=quiz_payload["slug"]).one_or_none()
                if not quiz:
                    quiz = Quiz(
                        module_id=module.id,
                        slug=quiz_payload["slug"],
                        title=quiz_payload["title"],
                        passing_score=quiz_payload["passing_score"],
                        question_set=quiz_payload["question_set"],
                    )
                    self.db.add(quiz)
                    self.db.flush()

        project_payload = payload.get("project")
        if project_payload:
            project = self.db.query(Project).filter_by(slug=project_payload["slug"]).one_or_none()
            if not project:
                project = Project(
                    track_id=track_id,
                    course_id=course.id,
                    slug=project_payload["slug"],
                    title=project_payload["title"],
                    description=project_payload["description"],
                    goal=project_payload["goal"],
                    project_type=ProjectType(project_payload["project_type"]),
                    portfolio_outcome=project_payload["portfolio_outcome"],
                    estimated_hours=project_payload["estimated_hours"],
                    difficulty=project_payload["difficulty"],
                    sort_order=project_payload["sort_order"],
                    template_config=project_payload.get("template_config", {}),
                    starter_repo_url=project_payload.get("starter_repo_url"),
                )
                self.db.add(project)
                self.db.flush()
            last_step_id = None
            for step_payload in project_payload.get("steps", []):
                step = self.db.query(ProjectStep).filter_by(slug=step_payload["slug"]).one_or_none()
                if not step:
                    step = ProjectStep(
                        project_id=project.id,
                        slug=step_payload["slug"],
                        title=step_payload["title"],
                        description=step_payload["description"],
                        step_type=ProjectStepType(step_payload["step_type"]),
                        sort_order=step_payload["sort_order"],
                        instruction_body=step_payload["instruction_body"],
                        hint_config=step_payload.get("hint_config", {}),
                        validation_type=ValidationType(step_payload["validation_type"]),
                        validation_config=step_payload["validation_config"],
                        unlock_after_step_id=last_step_id,
                    )
                    self.db.add(step)
                    self.db.flush()
                last_step_id = step.id
