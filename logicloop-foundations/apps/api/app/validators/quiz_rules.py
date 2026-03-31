from app.core.exceptions import api_error
from app.models.quiz import Quiz


def score_quiz(quiz: Quiz, answers: list[dict]) -> tuple[int, bool, dict]:
    questions = quiz.question_set.get("questions", [])
    if len(answers) != len(questions):
        raise api_error(400, "QUIZ_INCOMPLETE", "All quiz questions must be answered.")
    answer_map = {item["question_id"]: item["selected_option"] for item in answers}
    correct_count = 0
    missed_topics = []
    for question in questions:
        if answer_map.get(question["id"]) == question["correct_option"]:
            correct_count += 1
        else:
            missed_topics.append(question["prompt"])
    score = int((correct_count / len(questions)) * 100) if questions else 0
    return score, score >= quiz.passing_score, {
        "correct_count": correct_count,
        "total_count": len(questions),
        "missed_topics": missed_topics,
    }
