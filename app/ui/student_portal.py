from datetime import datetime
import math
import time
from zoneinfo import ZoneInfo
import streamlit as st
from app.core.quiz_engine import filter_questions, grade_submission
from app.services.db_service import log_student_result
from app.services.storage_service import (
    list_available_quizzes,
    load_allowed_students,
    load_private_key,
    load_public_quiz,
)

IST = ZoneInfo("Asia/Kolkata")

def render_student_portal():
    st.header("📝 Online Examination Portal")

    # Step 1: Student Roll Number (Password) Login
    if not st.session_state.get("student_authenticated"):
        st.info("Enter your authorized **Roll Number** (Password) to reveal your assigned exam.")
        roll_input = st.text_input("Roll Number (Password)", type="password", placeholder="e.g., NCC202601")

        if st.button("Unlock My Exam", type="primary"):
            clean_roll = roll_input.strip().upper()
            if not clean_roll:
                st.warning("Please enter your Roll Number.")
                return

            allowed_students = load_allowed_students()
            if clean_roll not in allowed_students:
                st.error("❌ Invalid Roll Number. Please check with your Admin.")
                return

            student_record = allowed_students[clean_roll]
            st.session_state["student_authenticated"] = True
            st.session_state["student_id"] = clean_roll
            st.session_state["student_name"] = student_record["name"]
            st.session_state["assigned_exams"] = student_record["exams"]
            st.rerun()
        return

    # Step 2: Reveal Only Assigned Exam(s) & Setup
    if not st.session_state.get("exam_started"):
        col_top1, col_top2 = st.columns([4, 1])
        with col_top1:
            st.success(
                f"👋 Welcome, **{st.session_state['student_name']}** (Roll No: **{st.session_state['student_id']}**)"
            )
        with col_top2:
            if st.button("Logout"):
                for k in ["student_authenticated", "student_id", "student_name", "assigned_exams"]:
                    st.session_state.pop(k, None)
                st.rerun()

        all_quizzes = list_available_quizzes()
        assigned = [e.lower() for e in st.session_state.get("assigned_exams", ["ALL"])]

        if "all" in assigned:
            visible_quizzes = all_quizzes
        else:
            visible_quizzes = [
                (qid, title)
                for qid, title in all_quizzes
                if title.strip().lower() in assigned or qid.strip().lower() in assigned
            ]

        if not visible_quizzes:
            st.warning("No exam is currently assigned to your Roll Number. Please contact your Admin.")
            return

        quiz_map = {title: qid for qid, title in visible_quizzes}
        selected_title = st.selectbox("Your Assigned Exam", list(quiz_map.keys()))
        public_quiz = load_public_quiz(quiz_map[selected_title])

        selected_sections = st.multiselect(
            "Select Sections / Topics",
            options=public_quiz.sections,
            default=public_quiz.sections,
        )

        max_q = len([q for q in public_quiz.questions if q.section in selected_sections])
        col3, col4 = st.columns(2)
        with col3:
            num_questions = st.slider(
                "Total Questions in Exam",
                min_value=1,
                max_value=max(1, max_q),
                value=max(1, max_q),
            )
        with col4:
            page_size = st.selectbox(
                "Questions Per Page",
                options=[5, 10, 20, 25, 50],
                index=1,
            )

        shuffle_q = st.checkbox("Shuffle Question Order", value=False)
        instant_mode = st.checkbox(
            "Instant Practice Mode (Reveal answer immediately after selecting an option)",
            value=True,
        )

        if st.button("Start Exam", type="primary"):
            if not selected_sections:
                st.warning("Please select at least one section.")
                return

            exam_questions = filter_questions(
                public_quiz.questions, selected_sections, num_questions, shuffle_q
            )
            st.session_state["exam_started"] = True
            st.session_state["exam_submitted"] = False
            st.session_state["instant_mode"] = instant_mode
            st.session_state["page_size"] = page_size
            st.session_state["current_page"] = 1
            st.session_state["quiz_id"] = public_quiz.quiz_id
            st.session_state["quiz_title"] = public_quiz.title
            st.session_state["exam_questions"] = exam_questions
            st.session_state["user_answers"] = {}
            st.session_state["start_time"] = time.time()
            st.session_state["test_given_time"] = datetime.now(IST).strftime("%Y-%m-%d %I:%M:%S %p")
            st.session_state["time_limit_sec"] = public_quiz.time_limit_minutes * 60
            st.rerun()
        return

    # Step 3: Active Paginated Exam Interface
    questions = st.session_state["exam_questions"]
    total_q = len(questions)
    page_size = st.session_state.get("page_size", 10)
    total_pages = max(1, math.ceil(total_q / page_size))
    current_page = min(st.session_state.get("current_page", 1), total_pages)

    elapsed = int(time.time() - st.session_state["start_time"])
    remaining = max(0, st.session_state["time_limit_sec"] - elapsed)
    instant_mode = st.session_state.get("instant_mode", True)

    if not st.session_state.get("exam_submitted"):
        mins, secs = divmod(remaining, 60)
        start_idx = (current_page - 1) * page_size
        end_idx = min(start_idx + page_size, total_q)

        st.warning(
            f"⏳ Time: **{mins:02d}:{secs:02d}** | "
            f"Started: **{st.session_state['test_given_time']}** | "
            f"Candidate: **{st.session_state['student_id']} — {st.session_state['student_name']}** | "
            f"Questions **{start_idx + 1}–{end_idx}** of **{total_q}**"
        )
        st.progress(end_idx / total_q)

        private_key = load_private_key(st.session_state["quiz_id"]) if instant_mode else None

        for idx in range(start_idx, end_idx):
            q = questions[idx]
            display_num = idx + 1
            st.markdown(f"**Q{display_num}. [{q.section}] {q.question_text}**")
            already_chosen = st.session_state["user_answers"].get(q.question_number)

            if instant_mode and already_chosen is not None:
                st.radio(
                    f"Q{display_num} options",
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
                    f"Select option for Q{display_num}",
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

        nav_col1, nav_col2, nav_col3 = st.columns([1, 2, 1])

        with nav_col1:
            if current_page > 1:
                if st.button("⬅️ Previous", use_container_width=True):
                    st.session_state["current_page"] = current_page - 1
                    st.rerun()

        with nav_col2:
            st.markdown(
                f"<div style='text-align: center; padding-top: 8px;'>"
                f"Page <b>{current_page}</b> of <b>{total_pages}</b> "
                f"(Questions {start_idx + 1}–{end_idx})"
                f"</div>",
                unsafe_allow_html=True,
            )

        with nav_col3:
            if current_page < total_pages:
                next_start = end_idx + 1
                next_end = min(end_idx + page_size, total_q)
                if st.button(f"Next ({next_start}–{next_end}) ➡️", type="primary", use_container_width=True):
                    st.session_state["current_page"] = current_page + 1
                    st.rerun()
            else:
                if st.button("✅ Finish & Submit Exam", type="primary", use_container_width=True):
                    st.session_state["force_submit"] = True

        if current_page < total_pages:
            if st.button("Submit Exam Early", type="secondary"):
                st.session_state["force_submit"] = True

        if st.session_state.get("force_submit") or remaining == 0:
            test_over_time = datetime.now(IST).strftime("%Y-%m-%d %I:%M:%S %p")
            taken_mins, taken_secs = divmod(elapsed, 60)
            time_taken_str = f"{taken_mins}m {taken_secs}s"

            private_key = load_private_key(st.session_state["quiz_id"])
            score, total, breakdown = grade_submission(
                st.session_state["user_answers"], private_key, questions
            )
            log_student_result(
                student_name=st.session_state["student_name"],
                student_id=st.session_state["student_id"],
                quiz_title=st.session_state["quiz_title"],
                score=score,
                total=total,
                test_given_time=st.session_state["test_given_time"],
                test_over_time=test_over_time,
                time_taken=time_taken_str,
            )
            st.session_state["exam_submitted"] = True
            st.session_state["force_submit"] = False
            st.session_state["final_score"] = (score, total, breakdown, test_over_time, time_taken_str)
            st.rerun()

    # Step 4: Post-Submission Scorecard & Inline Review
    else:
        score, total, breakdown, test_over_time, time_taken_str = st.session_state["final_score"]
        st.success(
            f"🎉 Exam Submitted! **{st.session_state['student_id']} — {st.session_state['student_name']}** "
            f"scored **{score} / {total}** ({round((score / total) * 100, 1)}%) | "
            f"Started: **{st.session_state['test_given_time']}** | Over: **{test_over_time}** ({time_taken_str})"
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

        if st.button("Exit & Logout"):
            for key in [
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
            ]:
                st.session_state.pop(key, None)
            st.rerun()
