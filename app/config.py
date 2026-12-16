import os
from pathlib import Path
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
UPLOADS_DIR = DATA_DIR / "uploads"
QUIZZES_DIR = DATA_DIR / "quizzes"
RESULTS_DIR = DATA_DIR / "results"

for folder in (UPLOADS_DIR, QUIZZES_DIR, RESULTS_DIR):
    folder.mkdir(parents=True, exist_ok=True)

def get_secret(key: str, default: str = "") -> str:
    if key in st.secrets:
        return st.secrets[key]
    return os.getenv(key, default)

GEMINI_API_KEY = get_secret("GEMINI_API_KEY")
ADMIN_PASSWORD = get_secret("ADMIN_PASSWORD", "admin123")
MODEL_NAME = "gemini-2.5-flash"

# Chunking settings to handle 40+ page PDFs and cross-page question splits
PAGES_PER_CHUNK = 5
PAGE_OVERLAP = 1
