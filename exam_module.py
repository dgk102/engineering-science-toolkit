"""Exam practice and sample mock-test interface for Engineering & Science Toolkit."""
import json
import time
import uuid
from pathlib import Path

import streamlit as st

BANK_FILE = Path(__file__).parent / "content" / "exams" / "question_bank.json"

EXAM_INFO = {
    "GRE": {
        "name": "GRE General Test",
        "description": "Graduate admissions practice across Quantitative and Verbal Reasoning.",
        "sections": ["Quantitative Reasoning", "Verbal Reasoning"],
        "format": "Current GRE structure includes Analytical Writing plus Verbal and Quantitative Reasoning measures. This starter bank contains selected multiple-choice practice only; it does not reproduce the full adaptive test or the writing task.",
        "official": "ETS",
        "url": "https://www.ets.org/gre/test-takers/general-test/prepare/test-structure.html",
    },
    "LSAT": {
        "name": "LSAT",
        "description": "Law school admissions practice in Logical Reasoning and Reading Comprehension.",
        "sections": ["Logical Reasoning", "Reading Comprehension"],
        "format": "The current multiple-choice LSAT includes Logical Reasoning and Reading Comprehension sections, with an additional unscored variable section. This starter bank is a short practice set, not a full LSAT administration.",
        "official": "LSAC",
        "url": "https://www.lsac.org/lsat/register-lsat/accommodations/specifications-lsat-and-lsat-argumentative-writing",
    },
    "SAT": {
        "name": "SAT",
        "description": "Digital SAT practice across Reading and Writing and Mathematics.",
        "sections": ["Reading and Writing", "Mathematics"],
        "format": "The digital SAT has Reading and Writing and Math sections, each divided into two adaptive modules. This starter bank is not adaptive and does not reproduce the full test or student-produced response mix.",
        "official": "College Board",
        "url": "https://satsuite.collegeboard.org/sat/whats-on-the-test/structure",
    },
    "ACT": {
        "name": "ACT",
        "description": "Practice English, Mathematics, Reading and optional Science.",
        "sections": ["English", "Mathematics", "Reading", "Science (Optional)"],
        "format": "The current ACT has required English, Math and Reading sections; Science and Writing are optional. This starter bank includes multiple-choice practice and does not include the optional essay.",
        "official": "ACT",
        "url": "https://www.act.org/content/act/en/products-and-services/the-act/test-preparation/act-exam-sections-and-structure.html",
    },
    "GMAT": {
        "name": "GMAT Exam",
        "description": "Business-school admissions practice in Quantitative, Verbal and Data Insights.",
        "sections": ["Quantitative Reasoning", "Verbal Reasoning", "Data Insights"],
        "format": "The current GMAT has Quantitative Reasoning, Verbal Reasoning and Data Insights sections. This starter bank uses selected multiple-choice formats and is not a full-length adaptive exam.",
        "official": "GMAC",
        "url": "https://www.mba.com/exams/gmat-exam/about/exam-structure",
    },
}


@st.cache_data
def load_question_bank():
    with BANK_FILE.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _start_session(exam, questions, mode, duration_minutes):
    session_id = uuid.uuid4().hex[:10]
    st.session_state["exam_active_session"] = {
        "session_id": session_id,
        "exam": exam,
        "mode": mode,
        "question_ids": [q["id"] for q in questions],
        "answers": {},
        "current": 0,
        "started_at": time.time(),
        "deadline": time.time() + duration_minutes * 60 if duration_minutes else None,
        "duration_minutes": duration_minutes,
        "status": "active",
        "auto_submitted": False,
    }
    # Remove stale widget values from a previous attempt.
    for key in list(st.session_state.keys()):
        if str(key).startswith("exam_answer_") or key in ("exam_nav",):
            del st.session_state[key]


def _get_questions(bank, ids):
    by_id = {q["id"]: q for q in bank}
    return [by_id[qid] for qid in ids if qid in by_id]


def _score(session, questions):
    correct = 0
    by_section = {}
    incorrect = []
    for q in questions:
        selected = session["answers"].get(q["id"])
        section = q["section"]
        stats = by_section.setdefault(section, {"correct": 0, "total": 0})
        stats["total"] += 1
        if selected == q["answer"]:
            correct += 1
            stats["correct"] += 1
        else:
            incorrect.append(q)
    return correct, by_section, incorrect


def _save_current_answer(qid, widget_key):
    selected = st.session_state.get(widget_key)
    session = st.session_state.get("exam_active_session")
    if session and session.get("status") == "active" and selected is not None:
        question = st.session_state.get("_exam_question_lookup", {}).get(qid)
        if question:
            try:
                session["answers"][qid] = question["choices"].index(selected)
            except ValueError:
                pass


def _move_to_question(index):
    session = st.session_state.get("exam_active_session")
    if session:
        session["current"] = max(0, min(index, len(session["question_ids"]) - 1))


def _finish_session(auto=False):
    session = st.session_state.get("exam_active_session")
    if session and session.get("status") == "active":
        session["status"] = "submitted"
        session["submitted_at"] = time.time()
        session["auto_submitted"] = auto


def _render_timer():
    session = st.session_state.get("exam_active_session")
    if not session or session.get("status") != "active" or not session.get("deadline"):
        return

    @st.fragment(run_every="1s")
    def clock():
        current = st.session_state.get("exam_active_session")
        if not current or current.get("status") != "active":
            return
        remaining = int(current["deadline"] - time.time())
        if remaining <= 0:
            _finish_session(auto=True)
            st.error("Time is up. Your answers have been submitted automatically.")
            st.rerun()
        else:
            minutes, seconds = divmod(remaining, 60)
            st.metric("Time remaining", f"{minutes:02d}:{seconds:02d}")
    clock()


def render_exam_page():
    bank = load_question_bank()
    st.title("Exam Mock Tests")
    st.write("Prepare with original practice questions, timed sample tests, explanations and performance review.")
    st.info(
        "These are independent practice materials, not official questions. A 20-question sample test is not "
        "a full-length exam and does not produce an official or predictive admissions score."
    )

    session = st.session_state.get("exam_active_session")
    if session and session.get("status") == "active":
        questions = _get_questions(bank, session["question_ids"])
        if not questions:
            st.error("This test session could not be loaded. Start a new practice set.")
            st.session_state.pop("exam_active_session", None)
            return
        st.subheader(f"{session['exam']} · {session['mode']}")
        st.caption(f"{len(questions)} questions · {len(session['answers'])} answered")
        _render_timer()

        current_index = min(session["current"], len(questions) - 1)
        question = questions[current_index]
        st.progress(len(session["answers"]) / len(questions))
        nav_options = list(range(1, len(questions) + 1))
        nav_choice = st.selectbox(
            "Go to question",
            nav_options,
            index=current_index,
            format_func=lambda n: f"Question {n}" + (
                " ✓" if questions[n - 1]["id"] in session["answers"] else ""
            ),
            key=f"exam_nav_{session['session_id']}",
        )
        session["current"] = nav_choice - 1
        current_index = session["current"]
        question = questions[current_index]
        st.markdown(f"**Question {current_index + 1} of {len(questions)}**")
        st.caption(f"{question['section']} · {question['topic']} · {question['difficulty']}")
        st.markdown(question["prompt"])

        widget_key = f"exam_answer_{session['session_id']}_{question['id']}"
        st.session_state["_exam_question_lookup"] = {q["id"]: q for q in questions}
        saved = session["answers"].get(question["id"])
        if widget_key not in st.session_state:
            st.session_state[widget_key] = question["choices"][saved] if saved is not None else None
        st.radio(
            "Select one answer",
            question["choices"],
            index=None,
            key=widget_key,
            on_change=_save_current_answer,
            args=(question["id"], widget_key),
        )
        # Ensure an answer is captured even if the user submits immediately after selection.
        selected_value = st.session_state.get(widget_key)
        if selected_value is not None:
            session["answers"][question["id"]] = question["choices"].index(selected_value)

        left, middle, right = st.columns([1, 1, 2])
        with left:
            st.button(
                "← Previous",
                disabled=current_index == 0,
                on_click=_move_to_question,
                args=(current_index - 1,),
                use_container_width=True,
                key=f"exam_prev_{session['session_id']}",
            )
        with middle:
            st.button(
                "Next →",
                disabled=current_index >= len(questions) - 1,
                on_click=_move_to_question,
                args=(current_index + 1,),
                use_container_width=True,
                key=f"exam_next_{session['session_id']}",
            )
        with right:
            st.caption(f"Answered: {len(session['answers'])}/{len(questions)}")
        st.divider()
        if st.button("Submit test and view results", type="primary", use_container_width=True, key=f"exam_submit_{session['session_id']}"):
            _finish_session()
            st.rerun()
        st.caption("Answers and explanations remain hidden until you submit the test.")
        return

    if session and session.get("status") == "submitted":
        questions = _get_questions(bank, session["question_ids"])
        correct, by_section, incorrect = _score(session, questions)
        total = len(questions)
        percent = (correct / total * 100) if total else 0
        st.subheader(f"{session['exam']} · Results")
        if session.get("auto_submitted"):
            st.warning("This attempt was automatically submitted when the timer expired.")
        a, b, c = st.columns(3)
        a.metric("Correct", f"{correct}/{total}")
        b.metric("Percentage", f"{percent:.1f}%")
        b.progress(percent / 100)
        c.metric("Incorrect / unanswered", len(incorrect))
        st.markdown("### Performance by section")
        for section, stats in by_section.items():
            pct = stats["correct"] / stats["total"] * 100
            st.write(f"**{section}:** {stats['correct']}/{stats['total']} ({pct:.0f}%)")
            st.progress(pct / 100)
        st.markdown("### Review answers")
        for i, q in enumerate(questions, start=1):
            chosen = session["answers"].get(q["id"])
            is_correct = chosen == q["answer"]
            with st.expander(
                f"{'✓' if is_correct else '✗'} Question {i} · {q['section']} · {q['topic']}",
                expanded=not is_correct,
            ):
                st.write(q["prompt"])
                st.write(f"**Your answer:** {q['choices'][chosen] if chosen is not None else 'Not answered'}")
                st.write(f"**Correct answer:** {q['choices'][q['answer']]}")
                st.write(f"**Explanation:** {q['explanation']}")
        x, y = st.columns(2)
        with x:
            if st.button("Retry incorrect questions", disabled=not incorrect, type="primary", use_container_width=True):
                _start_session(session["exam"], incorrect, "Retry incorrect", 0)
                st.rerun()
        with y:
            if st.button("Start another test", use_container_width=True):
                st.session_state.pop("exam_active_session", None)
                st.rerun()
        return

    # Landing page and test configuration
    st.subheader("Choose an exam")
    exam = st.selectbox("Exam", list(EXAM_INFO.keys()), format_func=lambda k: EXAM_INFO[k]["name"])
    info = EXAM_INFO[exam]
    st.write(info["description"])
    st.caption(info["format"])
    st.markdown(f"**Official format reference:** [{info['official']} exam structure]({info['url']})")

    exam_questions = [q for q in bank if q["exam"] == exam]
    st.write(f"**Starter question bank:** {len(exam_questions)} original questions")
    section = st.selectbox("Section", ["All sections"] + info["sections"])
    section_questions = [q for q in exam_questions if section == "All sections" or q["section"] == section]
    topic_options = ["All topics"] + sorted({q["topic"] for q in section_questions})
    topic = st.selectbox("Topic", topic_options)
    difficulty = st.selectbox("Difficulty", ["All levels", "Easy", "Medium", "Hard"])
    mode = st.radio("Test mode", ["Practice", "Timed sample mock test"], horizontal=True)
    if mode == "Practice":
        count = st.slider("Number of questions", min_value=5, max_value=len(exam_questions), value=len(exam_questions), step=1)
        st.caption("Practice mode is untimed. Answers and explanations appear after submission.")
        duration = 0
    else:
        count = len(exam_questions)
        duration = 0
    filtered = [
        q for q in exam_questions
        if (section == "All sections" or q["section"] == section)
        and (topic == "All topics" or q["topic"] == topic)
        and (difficulty == "All levels" or q["difficulty"] == difficulty)
    ]
    if mode != "Practice":
        count = len(filtered)
        duration = max(5, count * 1.5)
        st.caption(f"Timed sample: {count} questions in {duration:g} minutes. This is a short practice simulation, not official exam timing.")
    if len(filtered) < 5:
        st.warning(f"Only {len(filtered)} questions match these filters. Choose a broader section or difficulty.")
    elif mode == "Practice":
        count = min(count, len(filtered))
    if st.button("Start test", type="primary", disabled=len(filtered) < 5, use_container_width=True):
        selected = filtered[:count]
        _start_session(exam, selected, mode, duration if mode != "Practice" else 0)
        st.rerun()

    st.divider()
    st.subheader("Question bank coverage")
    coverage = {}
    for q in exam_questions:
        coverage[q["section"]] = coverage.get(q["section"], 0) + 1
    for sec, number in coverage.items():
        st.write(f"- **{sec}:** {number} questions")

    st.caption("Question sets are original educational content. Exam names and marks belong to their respective owners; this website is not affiliated with ETS, LSAC, College Board, ACT or GMAC.")
