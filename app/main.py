import sys
from pathlib import Path

# Add the root repo directory (/mount/src/enterprise-pdf-quiz) to Python's path
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import streamlit as st
from app.ui.admin_portal import render_admin_portal
from app.ui.student_portal import render_student_portal

st.set_page_config(
    page_title="Enterprise PDF Assessment Portal",
    page_icon="🎓",
    layout="wide",
)

def main():
    with st.sidebar:
        st.title("🎓 Exam System")
        role = st.radio("Select Portal", ["Student Exam Portal", "Admin Upload Portal"])
        st.divider()
        st.caption("Answers remain encrypted/isolated on the server until exam submission.")

    if role == "Student Exam Portal":
        render_student_portal()
    else:
        render_admin_portal()

if __name__ == "__main__":
    main()
