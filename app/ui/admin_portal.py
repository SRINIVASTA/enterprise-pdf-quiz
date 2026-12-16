import pandas as pd
import streamlit as st
from app.core.llm_parser import parse_pdf_chunks
from app.core.pdf_extractor import extract_overlapping_chunks
from app.core.security import verify_admin_password
from app.services.db_service import get_all_results
from app.services.storage_service import (
    fetch_repo_pdf_bytes,
    list_available_quizzes,
    list_repo_pdfs,
    load_allowed_students,
    save_allowed_students,
    save_parsed_quiz,
)

def render_admin_portal():
    if not st.session_state.get("admin_authenticated"):
        st.header("🔐 Admin Portal")
        pwd = st.text_input("Enter Admin Password", type="password")
        if st.button("Login", type="primary"):
            if verify_admin_password(pwd):
                st.session_state["admin_authenticated"] = True
                st.rerun()
            else:
                st.error("Invalid password.")
        return

    # Header with Logout Button
    head_col1, head_col2 = st.columns([5, 1])
    with head_col1:
        st.header("🔐 Admin Portal")
    with head_col2:
        st.write("")
        if st.button("🚪 Logout", type="secondary", use_container_width=True):
            for key in ["admin_authenticated", "preview_items", "loaded_pdf_bytes", "loaded_pdf_name"]:
                st.session_state.pop(key, None)
            st.rerun()

    tab_publish, tab_students, tab_results = st.tabs([
        "📤 Publish Exam (Repo PDF / Upload)",
        "👥 Assign Students & Exams",
        "📊 Student Results",
    ])

    # --- TAB 1: PUBLISH EXAM ---
    with tab_publish:
        source_mode = st.radio(
            "Select PDF Source",
            ["Select PDF already in GitHub Repo", "Upload New PDF from Computer"],
            horizontal=True,
        )

        pdf_bytes = None
        default_title = ""

        if source_mode == "Select PDF already in GitHub Repo":
            repo_pdfs = list_repo_pdfs()
            if not repo_pdfs:
                st.warning("No PDF files found in your GitHub repository yet.")
            else:
                pdf_map = {item["path"]: item["sha"] for item in repo_pdfs}
                selected_path = st.selectbox("Choose PDF from GitHub Repo", list(pdf_map.keys()))
                default_title = selected_path.split("/")[-1].replace(".pdf", "").replace(".PDF", "")
                if st.button("Load Selected Repo PDF"):
                    with st.spinner("Fetching PDF from GitHub..."):
                        st.session_state["loaded_pdf_bytes"] = fetch_repo_pdf_bytes(pdf_map[selected_path])
                        st.session_state["loaded_pdf_name"] = default_title
                        st.success(f"Loaded `{selected_path}` from GitHub!")

            pdf_bytes = st.session_state.get("loaded_pdf_bytes")
            default_title = st.session_state.get("loaded_pdf_name", default_title)
        else:
            uploaded_file = st.file_uploader("Upload Question Bank PDF", type=["pdf"])
            if uploaded_file:
                pdf_bytes = uploaded_file.read()
                default_title = uploaded_file.name.replace(".pdf", "").replace(".PDF", "")

        quiz_title = st.text_input("Exam Title", value=default_title, placeholder="e.g., NCC & NSS")
        time_limit = st.number_input("Time Limit (Minutes)", min_value=5, max_value=240, value=67)

        if pdf_bytes and quiz_title:
            if st.button("Extract & Parse Questions", type="primary"):
                progress_bar = st.progress(0, text="Reading PDF pages...")
                chunks = extract_overlapping_chunks(pdf_bytes)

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
                st.success(f"Exam published permanently! Quiz ID: `{quiz_id}`.")

    # --- TAB 2: ASSIGN ROLL NUMBERS (PASSWORDS) & EXAMS ---
    with tab_students:
        st.subheader("Student Roll Numbers (Login Passwords) & Exam Access")
        available_titles = [title for _, title in list_available_quizzes()]
        st.info(f"**Published Exams Available to Assign:** {', '.join(available_titles) if available_titles else 'None yet'}")
        st.caption(
            "Enter one student per line as: `Roll Number, Full Name, Exam Title` "
            "(use `ALL` as Exam Title to allow access to all exams)."
        )

        current_students = load_allowed_students()
        existing_lines = [
            f"{roll}, {info['name']}, {', '.join(info['exams'])}"
            for roll, info in current_students.items()
        ]

        students_text = st.text_area(
            "Roll Number (Password), Full Name, Assigned Exam",
            value="\n".join(existing_lines),
            height=220,
            placeholder="NCC202601, Ravi Kumar, NCC & NSS\nNCC202602, Ananya Sharma, NCC & NSS\nNSS202601, Karthik Reddy, ALL",
        )

        if st.button("💾 Save Student Passwords & Assignments", type="primary"):
            parsed_students = {}
            for line in students_text.splitlines():
                line = line.strip()
                if not line:
                    continue
                parts = [p.strip() for p in line.split(",")]
                roll = parts[0].upper()
                name = parts[1] if len(parts) >= 2 and parts[1] else "Student"
                exams = [e for e in parts[2:] if e] if len(parts) >= 3 else ["ALL"]
                parsed_students[roll] = {"name": name, "exams": exams}

            save_allowed_students(parsed_students)
            st.success(f"Saved {len(parsed_students)} student logins permanently!")
            st.rerun()

        if current_students:
            st.markdown("**Active Student Roll Passwords & Assigned Exams:**")
            st.dataframe(
                pd.DataFrame([
                    {
                        "Roll Number (Password)": r,
                        "Full Name": info["name"],
                        "Assigned Exam(s)": ", ".join(info["exams"]),
                    }
                    for r, info in current_students.items()
                ]),
                use_container_width=True,
                hide_index=True,
            )

    # --- TAB 3: STUDENT RESULTS ---
    with tab_results:
        df = get_all_results()
        st.dataframe(df, use_container_width=True)
        if not df.empty:
            st.download_button(
                "📥 Download Gradebook CSV",
                data=df.to_csv(index=False),
                file_name="gradebook_results.csv",
                mime="text/csv",
            )
