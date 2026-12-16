import base64
import json
import os
import re
from typing import Any, Dict, List, Optional, Tuple
import requests
import streamlit as st
from app.core.schemas import (
    ParsedQuestionItem,
    PrivateAnswerKey,
    PublicQuestion,
    PublicQuiz,
)

API_HOST = "api." + "github.com"

def _gh_config():
    token = st.secrets.get("GITHUB_TOKEN") or os.getenv("GITHUB_TOKEN", "")
    repo = st.secrets.get("GITHUB_REPO") or os.getenv("GITHUB_REPO", "SRINIVASTA/enterprise-pdf-quiz")
    headers = {
        "Authorization": f"Bearer {token.strip()}",
        "Accept": "application/vnd.github+json",
    }
    return repo.strip(), headers

def _gh_url(endpoint: str) -> str:
    repo, _ = _gh_config()
    clean_ep = endpoint.strip("/")
    return f"https://{API_HOST}/repos/{repo}/{clean_ep}"

def _gh_write_file(path: str, content_str: str, message: str):
    _, headers = _gh_config()
    url = _gh_url(f"contents/{path.strip('/')}")
    get_res = requests.get(url, headers=headers, timeout=10)
    sha = get_res.json().get("sha") if get_res.status_code == 200 else None

    payload = {
        "message": message,
        "content": base64.b64encode(content_str.encode("utf-8")).decode("utf-8"),
    }
    if sha:
        payload["sha"] = sha

    res = requests.put(url, headers=headers, json=payload, timeout=15)
    res.raise_for_status()

def _gh_read_file(path: str) -> Optional[str]:
    _, headers = _gh_config()
    url = _gh_url(f"contents/{path.strip('/')}")
    try:
        res = requests.get(url, headers=headers, timeout=10)
    except Exception:
        return None
    if res.status_code != 200:
        return None
    encoded = res.json().get("content", "")
    return base64.b64decode(encoded).decode("utf-8")

# --- GitHub Repository PDF Helpers ---

@st.cache_data(ttl=60)
def list_repo_pdfs() -> List[Dict[str, str]]:
    _, headers = _gh_config()
    url = _gh_url("git/trees/main?recursive=1")
    try:
        res = requests.get(url, headers=headers, timeout=10)
        if res.status_code != 200:
            return []
        tree = res.json().get("tree", [])
        return [
            {"path": item["path"], "sha": item["sha"]}
            for item in tree
            if item["type"] == "blob" and item["path"].lower().endswith(".pdf")
        ]
    except Exception:
        return []

def fetch_repo_pdf_bytes(blob_sha: str) -> bytes:
    _, headers = _gh_config()
    url = _gh_url(f"git/blobs/{blob_sha}")
    res = requests.get(url, headers=headers, timeout=20)
    res.raise_for_status()
    encoded = res.json().get("content", "")
    return base64.b64decode(encoded)

# --- Approved Student Roll Number (Password) -> Name & Assigned Exams ---

def save_allowed_students(students_dict: Dict[str, Dict[str, Any]]):
    """Saves {ROLL_NUMBER: {'name': Full Name, 'exams': ['Exam Title', ...]}} to GitHub."""
    cleaned = {}
    for roll, info in sorted(students_dict.items()):
        clean_roll = roll.strip().upper()
        if not clean_roll:
            continue
        cleaned[clean_roll] = {
            "name": info.get("name", "Student").strip(),
            "exams": [e.strip() for e in info.get("exams", ["ALL"]) if e.strip()],
        }

    _gh_write_file(
        "data/config/allowed_students.json",
        json.dumps({"students": cleaned}, indent=2),
        "Update student roll passwords and exam assignments",
    )
    st.cache_data.clear()

@st.cache_data(ttl=30)
def load_allowed_students() -> Dict[str, Dict[str, Any]]:
    """Loads {ROLL_NUMBER: {'name': Full Name, 'exams': [...]}} from GitHub."""
    raw = _gh_read_file("data/config/allowed_students.json")
    if raw:
        data = json.loads(raw).get("students", {})
        normalized = {}
        for roll, val in data.items():
            if isinstance(val, str):
                normalized[roll] = {"name": val, "exams": ["ALL"]}
            else:
                normalized[roll] = {
                    "name": val.get("name", "Student"),
                    "exams": val.get("exams", ["ALL"]),
                }
        return normalized
    return {}

# --- Quiz Storage ---

def slugify(text: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_-]+", "_", text.strip()).lower()

def save_parsed_quiz(title: str, time_limit_minutes: int, parsed_items: List[ParsedQuestionItem]) -> str:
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

    _gh_write_file(
        f"data/quizzes/{quiz_id}_public.json",
        public_payload.model_dump_json(indent=2),
        f"Publish public quiz: {title}",
    )
    _gh_write_file(
        f"data/quizzes/{quiz_id}_private.json",
        private_payload.model_dump_json(indent=2),
        f"Store private answer key: {title}",
    )
    st.cache_data.clear()
    return quiz_id

@st.cache_data(ttl=60)
def list_available_quizzes() -> List[Tuple[str, str]]:
    _, headers = _gh_config()
    url = _gh_url("contents/data/quizzes")
    try:
        res = requests.get(url, headers=headers, timeout=10)
    except Exception:
        return []

    if res.status_code != 200:
        return []

    quizzes = []
    for item in res.json():
        if item["name"].endswith("_public.json"):
            raw = _gh_read_file(item["path"])
            if raw:
                data = json.loads(raw)
                quizzes.append((data["quiz_id"], data["title"]))
    return quizzes

@st.cache_data(ttl=60)
def load_public_quiz(quiz_id: str) -> Optional[PublicQuiz]:
    raw = _gh_read_file(f"data/quizzes/{quiz_id}_public.json")
    return PublicQuiz.model_validate_json(raw) if raw else None

@st.cache_data(ttl=60)
def load_private_key(quiz_id: str) -> Optional[PrivateAnswerKey]:
    raw = _gh_read_file(f"data/quizzes/{quiz_id}_private.json")
    return PrivateAnswerKey.model_validate_json(raw) if raw else None
