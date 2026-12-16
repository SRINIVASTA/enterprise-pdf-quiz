import re
from typing import Dict, List
from app.core.schemas import ParsedQuestionItem

def parse_pdf_chunks(chunks: List[str], progress_callback=None) -> List[ParsedQuestionItem]:
    """
    100% offline, zero-API universal regex parser.
    Works with zero API keys on standard MCQ formats (1. / Q1., A) / (A) / a., Answer: / Ans:).
    """
    full_text = "\n".join(chunks)
    full_text = re.sub(r"--- PAGE \d+ ---", "", full_text)

    deduplicated: Dict[int, ParsedQuestionItem] = {}
    current_section = "General"

    section_pattern = re.compile(r"(PART\s+[IVX0-9]+\s*[-–—:]\s*[^\n]+)", re.IGNORECASE)
    question_blocks = re.split(r"\n(?=(?:Q\.?\s*)?\d+[\.\)]\s+)", full_text)

    total_blocks = len(question_blocks)
    for idx, block in enumerate(question_blocks):
        if progress_callback and idx % 10 == 0:
            progress_callback(min(idx + 1, total_blocks), total_blocks)

        sec_match = section_pattern.search(block)
        if sec_match:
            current_section = sec_match.group(1).strip()

        q_match = re.match(r"^(?:Q\.?\s*)?(\d+)[\.\)]\s+(.*?)(?=\n\s*(?:\(?[A-Da-d]\)?[\.\)]))", block, re.DOTALL)
        if not q_match:
            continue

        q_num = int(q_match.group(1))
        q_text = " ".join(q_match.group(2).split())

        options = re.findall(
            r"^\s*(\(?[A-Da-d]\)?[\.\)]\s*[^\n]+)",
            block,
            re.MULTILINE,
        )
        options = [opt.strip() for opt in options]

        ans_match = re.search(
            r"(?:Answer|Ans|Correct\s*Answer)\s*[:\-–]\s*\(?([A-Da-d])\)?[\.\)]?\s*([^\n]*)",
            block,
            re.IGNORECASE,
        )

        if len(options) >= 2 and ans_match:
            ans_letter = ans_match.group(1).upper()
            matched_option = next(
                (opt for opt in options if re.match(rf"^\(?{ans_letter}\)?[\.\)]", opt, re.IGNORECASE)),
                options[0],
            )

            deduplicated[q_num] = ParsedQuestionItem(
                question_number=q_num,
                section=current_section,
                question_text=q_text,
                options=options,
                correct_option=matched_option,
            )

    if progress_callback:
        progress_callback(total_blocks, total_blocks)

    return sorted(deduplicated.values(), key=lambda q: q.question_number)
