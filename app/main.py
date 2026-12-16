import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import streamlit as st
from app.ui.admin_portal import render_admin_portal
from app.ui.student_portal import render_student_portal
from app.ui.theme import inject_app_css, render_brand_footer

st.set_page_config(
    page_title="Enterprise Examination Portal",
    page_icon="🎓",
    layout="wide",
)

def main():
    inject_app_css()

    with st.sidebar:
        st.title("🎓 Exam System")
        role = st.radio(
            "Select Role",
            ["Student Exam Portal", "Admin Portal"],
            index=0,
        )
        st.divider()
        st.caption("Students require an Admin-approved Roll Number. Answers remain locked on the server.")

    if role == "Student Exam Portal":
        render_student_portal()
    else:
        render_admin_portal()

    render_brand_footer()

if __name__ == "__main__":
    main()
