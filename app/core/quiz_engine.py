import random
from typing import Dict, List, Tuple
from app.core.schemas import PrivateAnswerKey, PublicQuestion

def filter_questions(
    questions: List[PublicQuestion],
    selected_sections: List[str],
    question_limit: int,
    shuffle: bool = True,
) -> List[PublicQuestion]:
    filtered = [q for q in questions if q.section in selected_sections]
    if shuffle:
        filtered = random.sample(filtered, len(filtered))
    if question_limit > 0:
        filtered = filtered[:question_limit]
    return filtered

def grade_submission(
    user_answers: Dict[int, str],
    private_key: PrivateAnswerKey,
    questions_taken: List[PublicQuestion],
) -> Tuple[int, int, List[dict]]:
    """
    Grades student responses strictly on the server.
    Returns (score, total, detailed_breakdown).
    """
    score = 0
    total = len(questions_taken)
    breakdown = []

    for q in questions_taken:
        q_num = q.question_number
        chosen = user_answers.get(q_num, "Not Answered")
        correct = private_key.answers.get(q_num, "")
        is_correct = chosen.strip() == correct.strip()

        if is_correct:
            score += 1

        breakdown.append({
            "Q#": q_num,
            "Section": q.section,
            "Question": q.question_text,
            "Your Answer": chosen,
            "Correct Answer": correct,
            "Status": "✅ Correct" if is_correct else "❌ Incorrect",
        })

    return score, total, breakdown
