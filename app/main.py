import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import streamlit as st
from app.ui.admin_portal import render_admin_portal
from app.ui.student_portal import render_student_portal

st.set_page_config(
    page_title="Online Examination Portal",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed",
)

def main():
    # Check URL query parameter: ?portal=admin
    portal_mode = st.query_params.get("portal", "student").lower()

    if portal_mode == "admin":
        render_admin_portal()
    else:
        # Hide Streamlit's default sidebar completely for students
        st.markdown(
            """
            <style>
                [data-testid="stSidebar"] {display: none;}
                [data-testid="collapsedControl"] {display: none;}
            </style>
            """,
            unsafe_allow_html=True,
        )
        render_student_portal()

if __name__ == "__main__":
    main()
