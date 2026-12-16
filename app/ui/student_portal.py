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
        instant_mode = st.checkbox(
            "Instant Practice Mode (Reveal answer immediately after selecting an option)",
            value=True,
        )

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
            st.session_state["instant_mode"] = instant_mode
            st.session_state["quiz_id"] = public_quiz.quiz_id
            st.session_state["quiz_title"] = public_quiz.title
            st.session_state["student_name"] = student_name.strip()
            st.session_state["student_id"] = student_id.strip()
            st.session_state["exam_questions"] = exam_questions
            st.session_state["user_answers"] = {}
            st.session_state["start_time"] = time.time()
            st.session_state["time_limit_sec"] = public_quiz.time_limit_minutes * 60
            st.rerun()
        return

    # Step 2: Active Exam Interface
    questions = st.session_state["exam_questions"]
    elapsed = int(time.time() - st.session_state["start_time"])
    remaining = max(0, st.session_state["time_limit_sec"] - elapsed)
    instant_mode = st.session_state.get("instant_mode", True)

    if not st.session_state.get("exam_submitted"):
        mins, secs = divmod(remaining, 60)
        st.warning(
            f"⏳ Time Remaining: **{mins:02d}:{secs:02d}** | Candidate: **{st.session_state['student_name']}**"
        )

        # Load private key on server ONLY when needed to check a locked-in answer
        private_key = load_private_key(st.session_state["quiz_id"]) if instant_mode else None

        for idx, q in enumerate(questions, start=1):
            st.markdown(f"**Q{idx}. [{q.section}] {q.question_text}**")
            already_chosen = st.session_state["user_answers"].get(q.question_number)

            # If in Instant Mode and student already picked an option, lock it and reveal answer
            if instant_mode and already_chosen is not None:
                st.radio(
                    f"Q{idx} options",
                    options=q.options,
                    index=q.options.index(already_chosen),
                    key=f"locked_{q.question_number}",
                    disabled=True,
                    label_visibility="collapsed",
                )
                correct_ans = private_key.answers.get(q.question_number, "")
                if already_chosen.strip() == correct_ans.strip():
                    st.success(f"✅ **Correct!** Answer: **{correct_ans}**")
                else:
                    st.error(f"❌ **Incorrect.** You selected `{already_chosen}` | **Correct Answer: {correct_ans}**")
            else:
                choice = st.radio(
                    f"Select option for Q{idx}",
                    options=q.options,
                    index=q.options.index(already_chosen) if already_chosen in q.options else None,
                    key=f"radio_{q.question_number}",
                    label_visibility="collapsed",
                )
                if choice and choice != already_chosen:
                    st.session_state["user_answers"][q.question_number] = choice
                    if instant_mode:
                        st.rerun()

            st.divider()

        if st.button("Finish & Submit Final Score", type="primary") or remaining == 0:
            private_key = load_private_key(st.session_state["quiz_id"])
            score, total, breakdown = grade_submission(
                st.session_state["user_answers"], private_key, questions
            )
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

    # Step 3: Post-Submission Scorecard & Inline Review
    else:
        score, total, breakdown = st.session_state["final_score"]
        st.success(
            f"🎉 Exam Submitted! You scored **{score} / {total}** ({round((score/total)*100, 1)}%)"
        )

        st.subheader("Question-by-Question Answer Review")
        for idx, item in enumerate(breakdown, start=1):
            st.markdown(f"**Q{idx}. [{item['Section']}] {item['Question']}**")
            st.write(f"Your Answer: **{item['Your Answer']}**")
            if "✅" in item["Status"]:
                st.success(f"✅ Correct! Answer: **{item['Correct Answer']}**")
            else:
                st.error(f"❌ Incorrect. Correct Answer: **{item['Correct Answer']}**")
            st.divider()

        if st.button("Take Another Test"):
            for key in ["exam_started", "exam_submitted", "exam_questions", "final_score", "user_answers"]:
                st.session_state.pop(key, None)
            st.rerun()
