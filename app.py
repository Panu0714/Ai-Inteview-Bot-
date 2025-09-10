# app.py
import streamlit as st
from datetime import datetime
import json, os, uuid

from question_generator import generate_question_batch
from evaluation_model import evaluate_answer, analyze_soft_skills
from speech_to_text import get_speech_answer
from tts import speak_text
from utils import tech_labels, difficulty_plan, safe_filename, summarize_interview

st.set_page_config(page_title="AI-Powered Hiring & Interview System", page_icon="🤖", layout="centered")

st.title("🤖 AI-Powered  Interview System")
st.caption("Voice-first interviewing • AI-generated questions • Free local models • Automated hiring report")

# --- Candidate & Session Info ---
with st.form("candidate_form"):
    cols = st.columns(2)
    candidate_name = cols[0].text_input("Candidate Name*", placeholder="e.g., Pranav Burase")
    candidate_email = cols[1].text_input("Candidate Email*", placeholder="e.g., pranav@example.com")

    tech_choice = st.selectbox(
        "Select Interview Track*",
        list(tech_labels.keys()),
        help="Pick one stack or domain for this interview"
    )

    num_questions = st.slider("Total Questions", min_value=6, max_value=24, value=12, step=3,
                              help="Questions will be balanced across easy → medium → hard")
    enable_tts = st.checkbox("🔊 Speak questions (offline TTS)", value=True,
                             help="Uses pyttsx3 to speak questions on your machine")
    enable_stt = st.checkbox("🎤 Enable speech answers (local mic)", value=True,
                             help="Uses SpeechRecognition + microphone; text box is always available")

    submitted = st.form_submit_button("Start Interview ▶️")

if submitted:
    if not candidate_name or not candidate_email:
        st.error("Please provide candidate name and email to begin.")
        st.stop()

    st.session_state.session_id = str(uuid.uuid4())[:8]
    st.session_state.candidate = {
        "name": candidate_name.strip(),
        "email": candidate_email.strip(),
        "tech": tech_choice,
        "started_at": datetime.now().isoformat()
    }

    # Plan difficulty mix
    plan = difficulty_plan(num_questions)
    st.session_state.plan = plan

    # Generate questions
    with st.spinner("Generating interview questions with local AI..."):
        qbatch = generate_question_batch(tech_labels[tech_choice], plan)

    st.session_state.questions = qbatch
    st.session_state.answers = []
    st.session_state.qidx = 0
    st.session_state.enable_tts = enable_tts
    st.session_state.enable_stt = enable_stt

    st.success(f"Prepared {len(qbatch)} questions for {tech_choice}. Good luck!")
    st.rerun()

# --- Main Interview Flow ---
if "questions" in st.session_state and st.session_state.questions:
    qidx = st.session_state.qidx
    questions = st.session_state.questions

    # ✅ End of interview
    if qidx >= len(questions):
        st.success("✅ Interview complete. Generating hiring report...")
        answers = st.session_state.answers
        summary = summarize_interview(st.session_state.candidate, answers)

        # Decision logic
        tech_score = summary["technical_score"]
        soft_score = summary["soft_skills_score"]
        if tech_score >= 7.5 and soft_score >= 7.0:
            decision = "Hire"
        elif tech_score >= 6.0:
            decision = "Hold / Needs Improvement"
        else:
            decision = "Reject"

        st.subheader("📄 Hiring Report")
        st.markdown(f"""
- **Candidate:** {summary['candidate']['name']} ({summary['candidate']['email']})
- **Track:** {summary['candidate']['tech']}
- **Questions:** {summary['counts']['total']}  
   (Easy {summary['counts']['easy']}, Medium {summary['counts']['medium']}, Hard {summary['counts']['hard']})
- **Technical Score:** **{tech_score:.2f} / 10**
- **Soft Skills Score:** **{soft_score:.2f} / 10**
- **Final Recommendation:** **{decision}**
        """)

        with st.expander("See per-question details"):
            for i, row in enumerate(answers, 1):
                st.markdown(f"**Q{i} [{row['difficulty'].title()}]:** {row['question']}")
                st.markdown(f"- **Answer:** {row['answer'] or '*No answer*'}")
                st.markdown(f"- **Tech Score:** {row['score']:.2f}/10")
                st.markdown(f"- **Feedback:** {row['feedback']}")
                st.markdown("---")

        # Save report
        os.makedirs("reports", exist_ok=True)
        base = safe_filename(f"{summary['candidate']['name']}_{summary['candidate']['tech']}_{st.session_state.session_id}")
        json_path = os.path.join("reports", base + ".json")
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump({
                "summary": summary,
                "answers": answers,
                "decision": decision,
                "generated_at": datetime.now().isoformat(),
            }, f, ensure_ascii=False, indent=2)

        st.success(f"Report saved: `reports/{os.path.basename(json_path)}`")
        st.stop()

    # ✅ Ask current question
    row = questions[qidx]

    st.subheader(f"Q{qidx+1} [{row['difficulty'].title()}] • {row['topic']}")
    st.write(row["question"])

    colA, colB, colC = st.columns(3)
    if st.session_state.enable_tts and colA.button("🔊 Speak Question"):
        try:
            speak_text(row["question"])
        except Exception as e:
            st.warning(f"TTS error: {e}")

    use_hint = colB.checkbox("Show hints", key=f"hint_{qidx}", value=False)
    if use_hint and row.get("hints"):
        st.info(" • ".join(row["hints"]))

    # Answer via speech or text
    answer_text = ""
    if st.session_state.enable_stt and st.button("🎤 Answer with speech (record)"):
        with st.spinner("Listening... Speak now."):
            try:
                answer_text = get_speech_answer(timeout=6, phrase_time_limit=30)
                st.success("Captured speech.")
            except Exception as e:
                st.error(f"Speech error: {e}")

    answer_text = st.text_area("Or type your answer here:", value=answer_text, height=140, key=f"ans_{qidx}")

    # Submit
    if st.button("Submit Answer ➤"):
        with st.spinner("Evaluating answer with local AI..."):
            score, feedback = evaluate_answer(
                candidate_answer=answer_text or "",
                ideal_points=row["key_points"]
            )
            soft = analyze_soft_skills(answer_text or "")

        st.session_state.answers.append({
            "question": row["question"],
            "topic": row["topic"],
            "difficulty": row["difficulty"],
            "answer": answer_text,
            "score": score,
            "feedback": feedback,
            "soft": soft
        })
        st.session_state.qidx += 1
        st.rerun()

    st.progress((qidx + 1) / len(questions))
