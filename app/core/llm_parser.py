from typing import Dict, List
from google import genai
from google.genai import types
from app.config import GEMINI_API_KEY, MODEL_NAME
from app.core.schemas import ParsedQuestionItem, QuizExtractionBatch

SYSTEM_PROMPT = """
You are an expert exam digitization engine. Extract all multiple-choice questions from the provided PDF text chunk.

Rules:
1. Capture the exact 'question_number' as printed in the document.
2. Identify the active 'section' or 'part' header (e.g., 'PART I - NCC', 'PART II - NSS'). Carry the section name forward if a page doesn't repeat the header.
3. Extract clean 'question_text' without the options or answer line.
4. Extract all 'options' cleanly (e.g., ['A) ...', 'B) ...', 'C) ...', 'D) ...']).
5. Identify 'correct_option' and make sure it matches the EXACT string of the right choice in 'options'.
6. Ignore incomplete questions at the very bottom of a chunk if their options or answer are cut off—they will be captured completely in the next overlapping chunk.
"""

def parse_pdf_chunks(chunks: List[str], progress_callback=None) -> List[ParsedQuestionItem]:
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is missing. Please configure it in .streamlit/secrets.toml")

    client = genai.Client(api_key=GEMINI_API_KEY)
    deduplicated: Dict[int, ParsedQuestionItem] = {}
    last_known_section = "General"

    for idx, chunk in enumerate(chunks):
        if progress_callback:
            progress_callback(idx + 1, len(chunks))

        prompt = f"Current active section from previous pages: {last_known_section}\n\nText Chunk:\n{chunk}"

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                response_mime_type="application/json",
                response_schema=QuizExtractionBatch,
                temperature=0.0,
            ),
        )

        batch = QuizExtractionBatch.model_validate_json(response.text)

        for item in batch.questions:
            if item.section and item.section != "General":
                last_known_section = item.section
            elif last_known_section != "General":
                item.section = last_known_section

            # Only store complete questions; overwrite duplicates from page overlap
            if len(item.options) >= 2 and item.correct_option:
                deduplicated[item.question_number] = item

    return sorted(deduplicated.values(), key=lambda q: q.question_number)
