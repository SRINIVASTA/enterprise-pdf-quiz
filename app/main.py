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

def _logout_all():
    """Clears all active Admin and Student session keys cleanly."""
    keys_to_clear = [
        "admin_authenticated",
        "preview_items",
        "loaded_pdf_bytes",
        "loaded_pdf_name",
        "student_authenticated",
        "student_id",
        "student_name",
        "assigned_exams",
        "exam_started",
        "exam_submitted",
        "exam_questions",
        "final_score",
        "user_answers",
        "current_page",
        "force_submit",
        "test_given_time",
    ]
    for key in keys_to_clear:
        st.session_state.pop(key, None)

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

        # Always show a prominent Logout button in the sidebar whenever anyone is logged in
        if st.session_state.get("admin_authenticated"):
            st.success("Logged in as **Admin**")
            if st.button("🚪 Logout Admin", type="primary", use_container_width=True):
                _logout_all()
                st.rerun()
            st.divider()
        elif st.session_state.get("student_authenticated"):
            st.info(f"Logged in: **{st.session_state.get('student_id')}**")
            if st.button("🚪 Logout Student", type="primary", use_container_width=True):
                _logout_all()
                st.rerun()
            st.divider()

        st.caption("Students require an Admin-approved Roll Number. Answers remain locked on the server.")

    if role == "Student Exam Portal":
        render_student_portal()
    else:
        render_admin_portal()

    render_brand_footer()

if __name__ == "__main__":
    main()

