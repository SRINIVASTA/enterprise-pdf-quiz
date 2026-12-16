import time
import pandas as pd
import streamlit as st
from app.core.quiz_engine import filter_questions, grade_submission
from app.services.db_service import log_student_result
from app.services.storage_service import (
    list_available_quizzes,
    load_private_key,
    load_public_quiz,
)

def render_student_portal():
    st.header("📝 Online Examination Portal")

    quizzes = list_available_quizzes()
    if not quizzes:
        st.info("No active exams available right now. Please check back later.")
        return

    # Step 1: Exam Setup & Registration
    if not st.session_state.get("exam_started"):
        quiz_map = {title: qid for qid, title in quizzes}
        selected_title = st.selectbox("Select Exam", list(quiz_map.keys()))
        public_quiz = load_public_quiz(quiz_map[selected_title])

        col1, col2 = st.columns(2)
        with col1:
            student_name = st.text_input("Full Name")
        with col2:
            student_id = st.text_input("Roll Number / Cadet ID")

        selected_sections = st.multiselect(
            "Select Sections / Topics",
            options=public_quiz.sections,
            default=public_quiz.sections,
        )

        max_q = len([q for q in public_quiz.questions if q.section in selected_sections])
        num_questions = st.slider(
            "Number of Questions",
            min_value=1,
            max_value=max(1, max_q),
            value=min(25, max(1, max_q)),
        )
        shuffle_q = st.checkbox("Shuffle Question Order", value=True)

        if st.button("Start Exam", type="primary"):
            if not student_name.strip() or not student_id.strip():
                st.warning("Please enter your Name and Roll Number before starting.")
                return
            if not selected_sections:
                st.warning("Please select at least one section.")
                return

            exam_questions = filter_questions(
                public_quiz.questions, selected_sections, num_questions, shuffle_q
            )
            st.session_state["exam_started"] = True
            st.session_state["exam_submitted"] = False
            st.session_state["quiz_id"] = public_quiz.quiz_id
            st.session_state["quiz_title"] = public_quiz.title
            st.session_state["student_name"] = student_name.strip()
            st.session_state["student_id"] = student_id.strip()
            st.session_state["exam_questions"] = exam_questions
            st.session_state["start_time"] = time.time()
            st.session_state["time_limit_sec"] = public_quiz.time_limit_minutes * 60
            st.rerun()
        return

    # Step 2: Active Exam Interface (Zero answers exist in session_state)
    questions = st.session_state["exam_questions"]
    elapsed = int(time.time() - st.session_state["start_time"])
    remaining = max(0, st.session_state["time_limit_sec"] - elapsed)

    if not st.session_state.get("exam_submitted"):
        mins, secs = divmod(remaining, 60)
        st.warning(f"⏳ Time Remaining: **{mins:02d}:{secs:02d}** | Candidate: **{st.session_state['student_name']}**")

        with st.form("exam_form"):
            user_answers = {}
            for idx, q in enumerate(questions, start=1):
                st.markdown(f"**Q{idx}. [{q.section}] {q.question_text}**")
                choice = st.radio(
                    f"Select option for Q{idx}",
                    options=q.options,
                    index=None,
                    key=f"q_{q.question_number}",
                    label_visibility="collapsed",
                )
                if choice:
                    user_answers[q.question_number] = choice
                st.divider()

            submitted = st.form_submit_button("Submit Exam", type="primary")

        if submitted or remaining == 0:
            private_key = load_private_key(st.session_state["quiz_id"])
            score, total, breakdown = grade_submission(user_answers, private_key, questions)
            log_student_result(
                st.session_state["student_name"],
                st.session_state["student_id"],
                st.session_state["quiz_title"],
                score,
                total,
            )
            st.session_state["exam_submitted"] = True
            st.session_state["final_score"] = (score, total, breakdown)
            st.rerun()

    # Step 3: Post-Submission Scorecard
    else:
        score, total, breakdown = st.session_state["final_score"]
        st.success(f"🎉 Exam Submitted! You scored **{score} / {total}** ({round((score/total)*100, 1)}%)")
        st.subheader("Answer Key & Performance Review")
        st.dataframe(pd.DataFrame(breakdown), use_container_width=True)

        if st.button("Take Another Test"):
            for key in ["exam_started", "exam_submitted", "exam_questions", "final_score"]:
                st.session_state.pop(key, None)
            st.rerun()
