from datetime import datetime
import pandas as pd
from app.config import RESULTS_DIR

RESULTS_FILE = RESULTS_DIR / "student_results.csv"

def log_student_result(
    student_name: str,
    student_id: str,
    quiz_title: str,
    score: int,
    total: int,
):
    percentage = round((score / total) * 100, 2) if total > 0 else 0.0
    record = pd.DataFrame([{
        "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Student Name": student_name,
        "Student ID": student_id,
        "Exam Title": quiz_title,
        "Score": score,
        "Total": total,
        "Percentage": f"{percentage}%",
    }])

    if RESULTS_FILE.exists():
        record.to_csv(RESULTS_FILE, mode="a", header=False, index=False)
    else:
        record.to_csv(RESULTS_FILE, mode="w", header=True, index=False)

def get_all_results() -> pd.DataFrame:
    if RESULTS_FILE.exists():
        return pd.read_csv(RESULTS_FILE)
    return pd.DataFrame(columns=["Timestamp", "Student Name", "Student ID", "Exam Title", "Score", "Total", "Percentage"])
