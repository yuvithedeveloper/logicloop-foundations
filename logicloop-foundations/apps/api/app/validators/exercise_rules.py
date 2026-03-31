from app.core.exceptions import api_error
from app.models.exercise import Exercise, ExerciseType


def validate_exercise_submission(exercise: Exercise, answer_payload: dict) -> tuple[bool, int, dict]:
    if exercise.exercise_type in {ExerciseType.mcq, ExerciseType.logic_trace, ExerciseType.code_reading}:
        selected = answer_payload.get("selected_option")
        if not selected:
            raise api_error(400, "INVALID_ANSWER_SHAPE", "selected_option is required.")
        correct = exercise.validation_config.get("correct_option")
        passed = selected == correct
        return passed, 100 if passed else 0, {
            "summary": "Correct." if passed else "Try again.",
            "checks": [{"key": "correct_option", "passed": passed, "message": "Selected option was evaluated."}],
        }
    if exercise.exercise_type == ExerciseType.short_answer:
        answer = (answer_payload.get("short_answer") or "").strip().lower()
        accepted = [item.strip().lower() for item in exercise.validation_config.get("accepted_answers", [])]
        passed = answer in accepted
        return passed, 100 if passed else 0, {
            "summary": "Accepted." if passed else "Answer did not match an accepted response.",
            "checks": [{"key": "accepted_answer", "passed": passed, "message": "Short answer was evaluated."}],
        }
    if exercise.exercise_type == ExerciseType.code_writing:
        code = answer_payload.get("code")
        if not code:
            raise api_error(400, "INVALID_ANSWER_SHAPE", "code is required.")
        required_substrings = exercise.validation_config.get("required_substrings", [])
        checks = []
        passed = True
        for substring in required_substrings:
            contains = substring in code
            checks.append({"key": f"contains_{substring}", "passed": contains, "message": f"Code must include {substring}."})
            passed = passed and contains
        return passed, 100 if passed else 0, {
            "summary": "Code passed static checks." if passed else "Code failed static checks.",
            "checks": checks,
        }
    raise api_error(400, "INVALID_ANSWER_SHAPE", "Unsupported exercise type.")
