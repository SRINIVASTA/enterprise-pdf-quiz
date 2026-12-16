from datetime import datetime
import io
from zoneinfo import ZoneInfo
import pandas as pd
import streamlit as st
from app.services.storage_service import _gh_read_file, _gh_write_file

RESULTS_PATH = "data/results/student_results.csv"
IST = ZoneInfo("Asia/Kolkata")

COLUMNS = [
    "Student Name",
    "Student ID",
    "Exam Title",
    "Test Given Time",
    "Test Over Time",
    "Time Taken",
    "Score",
    "Total",
    "Percentage",
]

def get_all_results() -> pd.DataFrame:
    raw_csv = _gh_read_file(RESULTS_PATH)
    if raw_csv:
        df = pd.read_csv(io.StringIO(raw_csv))
        # Ensure older CSV records remain compatible with new columns
        for col in COLUMNS:
            if col not in df.columns:
                df[col] = df["Timestamp"] if "Timestamp" in df.columns and "Time" in col else "-"
        return df[COLUMNS]
    return pd.DataFrame(columns=COLUMNS)

def log_student_result(
    student_name: str,
    student_id: str,
    quiz_title: str,
    score: int,
    total: int,
    test_given_time: str = "",
    test_over_time: str = "",
    time_taken: str = "",
):
    existing_df = get_all_results()
    percentage = round((score / total) * 100, 2) if total > 0 else 0.0
    now_ist = datetime.now(IST).strftime("%Y-%m-%d %I:%M:%S %p")

    new_row = pd.DataFrame([{
        "Student Name": student_name,
        "Student ID": student_id,
        "Exam Title": quiz_title,
        "Test Given Time": test_given_time or now_ist,
        "Test Over Time": test_over_time or now_ist,
        "Time Taken": time_taken or "-",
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
