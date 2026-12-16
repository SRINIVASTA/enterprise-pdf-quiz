import pandas as pd
import streamlit as st
from app.core.llm_parser import parse_pdf_chunks
from app.core.pdf_extractor import extract_overlapping_chunks
from app.core.security import verify_admin_password
from app.services.db_service import get_all_results
from app.services.github_traffic_service import fetch_github_traffic
from app.services.storage_service import save_parsed_quiz
from src.ui_components import (
    render_kpi_header,
    render_styled_audit_table,
    render_traffic_charts,
)


def render_admin_portal():
    st.header("🔐 Admin Portal — PDF Exam Generator")

    if not st.session_state.get("admin_authenticated"):
        pwd = st.text_input("Enter Admin Password", type="password")
        if st.button("Login"):
            if verify_admin_password(pwd):
                st.session_state["admin_authenticated"] = True
                st.rerun()
            else:
                st.error("Invalid password.")
        return

    tab_upload, tab_results, tab_traffic = st.tabs([
        "📤 Upload & Publish PDF",
        "📊 Student Results",
        "📈 GitHub Repo Traffic",
    ])

    with tab_upload:
        uploaded_file = st.file_uploader("Upload Question Bank PDF (Any Format)", type=["pdf"])
        quiz_title = st.text_input("Exam Title", placeholder="e.g., NCC & NSS Mock Test 2026")
        time_limit = st.number_input("Time Limit (Minutes)", min_value=5, max_value=240, value=67)

        if uploaded_file and quiz_title:
            if st.button("Extract & Parse Questions", type="primary"):
                progress_bar = st.progress(0, text="Reading PDF pages...")
                chunks = extract_overlapping_chunks(uploaded_file.read())

                def update_progress(current, total):
                    progress_bar.progress(current / total, text=f"Parsing batch {current} of {total}...")

                try:
                    parsed_items = parse_pdf_chunks(chunks, progress_callback=update_progress)
                    st.session_state["preview_items"] = parsed_items
                    progress_bar.empty()
                    st.success(f"Extracted {len(parsed_items)} questions successfully!")
                except Exception as e:
                    st.error(f"Parsing error: {e}")

        if "preview_items" in st.session_state and st.session_state["preview_items"]:
            items = st.session_state["preview_items"]
            st.subheader("Preview Extracted Questions & Hidden Key")
            preview_df = pd.DataFrame([
                {
                    "Q#": q.question_number,
                    "Section": q.section,
                    "Question": q.question_text,
                    "Options": " | ".join(q.options),
                    "Hidden Answer": q.correct_option,
                }
                for q in items
            ])
            st.dataframe(preview_df, use_container_width=True, height=300)

            if st.button("✅ Publish Exam (Hide Answers from Students)", type="primary"):
                quiz_id = save_parsed_quiz(quiz_title, int(time_limit), items)
                del st.session_state["preview_items"]
                st.success(f"Exam published! Quiz ID: `{quiz_id}`. Answers are now locked on the server.")

    with tab_results:
        df = get_all_results()
        st.dataframe(df, use_container_width=True)
        if not df.empty:
            st.download_button(
                "Download Gradebook CSV",
                data=df.to_csv(index=False),
                file_name="gradebook_results.csv",
                mime="text/csv",
            )

    with tab_traffic:
        gh_token = st.secrets.get("GITHUB_TOKEN", "")
        col1, col2 = st.columns(2)
        with col1:
            gh_owner = st.text_input("GitHub Username / Owner", value="SRINIVASTA")
        with col2:
            gh_repos = st.text_input("Repositories (comma-separated)", value="enterprise-pdf-quiz")

        if not gh_token:
            gh_token = st.text_input("GitHub Personal Access Token (repo scope)", type="password")

        if st.button("Load Traffic Analytics", type="primary"):
            if not gh_token:
                st.warning("Please provide a GitHub token to fetch traffic metrics.")
            else:
                traffic_df = fetch_github_traffic(gh_token, gh_owner, gh_repos.split(","))
                if traffic_df.empty:
                    st.info("No traffic data returned. Check your token permissions or repository names.")
                else:
                    render_kpi_header(traffic_df)
                    st.divider()
                    render_traffic_charts(traffic_df)
                    st.divider()
                    render_styled_audit_table(traffic_df)
