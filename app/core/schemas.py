from typing import Dict, List, Optional
from pydantic import BaseModel, Field

class PublicQuestion(BaseModel):
    question_number: int = Field(description="Original question number from the PDF")
    section: str = Field(default="General", description="Part, section, or topic header")
    question_text: str = Field(description="The question stem without options or answers")
    options: List[str] = Field(description="List of choices, e.g., ['A) Option 1', 'B) Option 2']")

class ParsedQuestionItem(PublicQuestion):
    correct_option: str = Field(description="The exact matching option string from the options list")
    explanation: Optional[str] = Field(default=None, description="Optional explanation if present")

class QuizExtractionBatch(BaseModel):
    questions: List[ParsedQuestionItem]

class PublicQuiz(BaseModel):
    quiz_id: str
    title: str
    time_limit_minutes: int
    sections: List[str]
    questions: List[PublicQuestion]

class PrivateAnswerKey(BaseModel):
    quiz_id: str
    # Maps question_number -> correct_option string
    answers: Dict[int, str]
