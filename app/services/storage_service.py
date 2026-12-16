import json
import re
from typing import List, Optional, Tuple
from app.config import QUIZZES_DIR
from app.core.schemas import (
    ParsedQuestionItem,
    PrivateAnswerKey,
    PublicQuestion,
    PublicQuiz,
)

def slugify(text: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_-]+", "_", text.strip()).lower()

def save_parsed_quiz(
    title: str,
    time_limit_minutes: int,
    parsed_items: List[ParsedQuestionItem],
) -> str:
    """
    Splits parsed items into TWO separate JSON files:
    1. *_public.json (Safe to load in student UI; contains ZERO answers)
    2. *_private.json (Stays strictly on the server for grading)
    """
    quiz_id = slugify(title)
    sections = sorted(list({item.section for item in parsed_items}))

    public_questions = [
        PublicQuestion(
            question_number=item.question_number,
            section=item.section,
            question_text=item.question_text,
            options=item.options,
        )
        for item in parsed_items
    ]

    public_payload = PublicQuiz(
        quiz_id=quiz_id,
        title=title,
        time_limit_minutes=time_limit_minutes,
        sections=sections,
        questions=public_questions,
    )

    private_payload = PrivateAnswerKey(
        quiz_id=quiz_id,
        answers={item.question_number: item.correct_option for item in parsed_items},
    )

    public_path = QUIZZES_DIR / f"{quiz_id}_public.json"
    private_path = QUIZZES_DIR / f"{quiz_id}_private.json"

    public_path.write_text(public_payload.model_dump_json(indent=2), encoding="utf-8")
    private_path.write_text(private_payload.model_dump_json(indent=2), encoding="utf-8")

    return quiz_id

def list_available_quizzes() -> List[Tuple[str, str]]:
    quizzes = []
    for path in sorted(QUIZZES_DIR.glob("*_public.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        quizzes.append((data["quiz_id"], data["title"]))
    return quizzes

def load_public_quiz(quiz_id: str) -> Optional[PublicQuiz]:
    path = QUIZZES_DIR / f"{quiz_id}_public.json"
    if not path.exists():
        return None
    return PublicQuiz.model_validate_json(path.read_text(encoding="utf-8"))

def load_private_key(quiz_id: str) -> Optional[PrivateAnswerKey]:
    path = QUIZZES_DIR / f"{quiz_id}_private.json"
    if not path.exists():
        return None
    return PrivateAnswerKey.model_validate_json(path.read_text(encoding="utf-8"))
