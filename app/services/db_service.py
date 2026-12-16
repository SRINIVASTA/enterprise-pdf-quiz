from datetime import datetime
import io
import pandas as pd
import streamlit as st
from app.services.storage_service import _gh_read_file, _gh_write_file

RESULTS_PATH = "data/results/student_results.csv"
COLUMNS = ["Timestamp", "Student Name", "Student ID", "Exam Title", "Score", "Total", "Percentage"]

def get_all_results() -> pd.DataFrame:
    raw_csv = _gh_read_file(RESULTS_PATH)
    if raw_csv:
        return pd.read_csv(io.StringIO(raw_csv))
    return pd.DataFrame(columns=COLUMNS)

def log_student_result(
    student_name: str,
    student_id: str,
    quiz_title: str,
    score: int,
    total: int,
):
    existing_df = get_all_results()
    percentage = round((score / total) * 100, 2) if total > 0 else 0.0

    new_row = pd.DataFrame([{
        "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Student Name": student_name,
        "Student ID": student_id,
        "Exam Title": quiz_title,
        "Score": score,
        "Total": total,
        "Percentage": f"{percentage}%",
    }])

    updated_df = pd.concat([existing_df, new_row], ignore_index=True)
    _gh_write_file(
        RESULTS_PATH,
        updated_df.to_csv(index=False),
        f"Log result: {student_name} ({quiz_title})",
    )
    st.cache_data.clear()
