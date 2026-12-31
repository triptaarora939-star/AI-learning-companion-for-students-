import streamlit as st
import pandas as pd
from pathlib import Path
from modules.database import init_db, add_student, get_student, save_quiz_result, get_results
from modules.predictor import predict_status, build_learning_plan
from modules.rag import extract_pdf_text, split_into_chunks, retrieve_chunks
from modules.llm import generate_answer

ROOT = Path(__file__).parent
DATA_DIR = ROOT / "data"
MATERIAL_DIR = ROOT / "study_material"

st.set_page_config(page_title="LearnMate AI", page_icon="📚", layout="wide")
init_db()

st.title("📚 LearnMate AI")
st.caption("Your personal learning companion | SIC 2.0-24 – Education")

with st.sidebar:
    st.header("Student profile")
    name = st.text_input("Your name", value=st.session_state.get("student_name", "Student"))
    email = st.text_input("Email (optional)", value=st.session_state.get("student_email", ""))
    if st.button("Save profile", use_container_width=True):
        sid = add_student(name.strip() or "Student", email.strip())
        st.session_state.student_id = sid
        st.session_state.student_name = name.strip() or "Student"
        st.session_state.student_email = email.strip()
        st.success("Profile saved.")
    st.divider()
    st.markdown("**Navigation**")
    page = st.radio(
        "Choose a section",
        ["Dashboard", "Take a quiz", "Study assistant (RAG)", "My progress", "ML practice lab"],
        label_visibility="collapsed"
    )

if "student_id" not in st.session_state:
    sid = add_student(name.strip() or "Student", email.strip())
    st.session_state.student_id = sid
    st.session_state.student_name = name.strip() or "Student"

student_id = st.session_state.student_id
student_name = st.session_state.get("student_name", name or "Student")

# A small starter question bank. Add more questions in quiz_bank.json.
with open(ROOT / "quiz_bank.json", "r", encoding="utf-8") as f:
    quiz_bank = json.load(f)

if page == "Dashboard":
    st.subheader(f"Welcome, {student_name}!")
    results = get_results(student_id)
    c1, c2, c3 = st.columns(3)
    c1.metric("Quiz attempts", len(results))
    avg = round(sum(r["percentage"] for r in results) / len(results), 1) if results else 0
    c2.metric("Average score", f"{avg}%")
    c3.metric("Subjects available", len(quiz_bank))
    st.info("Start with a short quiz. Your results will help LearnMate suggest what to revise next.")
    st.markdown("### Available subjects")
    for subject, topics in quiz_bank.items():
        st.markdown(f"- **{subject}** — {', '.join(topics.keys())}")
    st.markdown("### How this prototype works")
    st.write("Quiz scores → transparent rule-based learning status → personalized revision suggestions. "
             "The study assistant can retrieve relevant passages from your uploaded PDF or sample notes.")

elif page == "Take a quiz":
    st.subheader("Knowledge check")
    subject = st.selectbox("Choose a subject", list(quiz_bank.keys()))
    topic = st.selectbox("Choose a topic", list(quiz_bank[subject].keys()))
    questions = quiz_bank[subject][topic]
    st.caption(f"{len(questions)} questions | Each question is worth one mark.")
    with st.form("quiz_form"):
        answers = []
        for i, q in enumerate(questions):
            answers.append(st.radio(f"{i+1}. {q['question']}", q["options"], key=f"{subject}_{topic}_{i}"))
        submitted = st.form_submit_button("Submit quiz", type="primary")
    if submitted:
        correct = sum(1 for a, q in zip(answers, questions) if a == q["answer"])
        total = len(questions)
        percentage = round(correct / total * 100, 1)
        save_quiz_result(student_id, subject, topic, correct, total, percentage)
        st.success(f"You scored {correct}/{total} ({percentage}%).")
        st.markdown("### Answer review")
        for i, q in enumerate(questions):
            is_right = answers[i] == q["answer"]
            st.write(f"{'✅' if is_right else '❌'} **Q{i+1}:** {q['question']}")
            st.write(f"Correct answer: **{q['answer']}**")
            st.caption(q.get("explanation", ""))
        status, reason = predict_status(percentage)
        st.info(f"Learning status: **{status}** — {reason}")
        st.caption("A quiz score is only a rough learning signal, not a definitive measure of ability.")

elif page == "Study assistant (RAG)":
    st.subheader("Ask questions about your study material")
    st.write("Upload a text-based PDF, or use the included sample DBMS notes. The prototype retrieves relevant passages using TF-IDF.")
    uploaded = st.file_uploader("Upload study PDF", type=["pdf"])
    if uploaded:
        try:
            text = extract_pdf_text(uploaded)
        except Exception as e:
            text = ""
            st.error(f"Could not read this PDF: {e}")
    else:
        sample = MATERIAL_DIR / "sample_dbms_notes.txt"
        text = sample.read_text(encoding="utf-8") if sample.exists() else ""
        st.caption("Using study_material/sample_dbms_notes.txt")
    if not text.strip():
        st.warning("No readable text was found. Scanned PDFs need OCR, which is not included in this beginner version.")
    else:
        chunks = split_into_chunks(text)
        question = st.text_input("Your question", placeholder="Explain database normalization in simple words")
        if st.button("Find an answer", type="primary", disabled=not question.strip()):
            matches = retrieve_chunks(question, chunks, top_k=3)
            if not matches:
                st.warning("I could not find a sufficiently relevant passage. Try different wording or check the document.")
            else:
                context = "\n\n".join(m["text"] for m in matches)
                answer = generate_answer(question, context)
                st.markdown("### Answer")
                st.write(answer)
                st.markdown("### Retrieved passages")
                for idx, match in enumerate(matches, 1):
                    with st.expander(f"Passage {idx} | relevance score {match['score']:.3f}"):
                        st.write(match["text"])
                st.caption("TF-IDF is keyword-based retrieval; it may miss relevant passages phrased differently.")

elif page == "My progress":
    st.subheader("Your learning history")
    results = get_results(student_id)
    if not results:
        st.info("No quiz attempts yet. Complete a quiz to see your progress.")
    else:
        df = pd.DataFrame(results)
        st.dataframe(df[["created_at", "subject", "topic", "score", "total", "percentage"]], use_container_width=True, hide_index=True)
        st.line_chart(df.groupby("created_at")["percentage"].mean())
        st.markdown("### Recommended next steps")
        plan = build_learning_plan(results)
        if plan:
            for item in plan:
                st.markdown(f"- **{item['subject']} – {item['topic']}**: {item['status']} ({item['latest_score']}%) — {item['reason']}")
        else:
            st.write("Complete a few quizzes to receive topic-level suggestions.")

elif page == "ML practice lab":
    st.subheader("Optional ML experiment – synthetic data only")
    st.warning("This lab uses randomly generated example data. It is for learning how model training works, not for real student evaluation or validated predictions.")
    csv_path = DATA_DIR / "synthetic_training_data.csv"
    df = pd.read_csv(csv_path)
    st.write("Preview of the generated dataset:")
    st.dataframe(df.head(12), use_container_width=True, hide_index=True)
    st.caption(f"{len(df)} synthetic rows. Target column: needs_revision (1 = yes, 0 = no).")
    if st.button("Train a small Logistic Regression demo"):
        from sklearn.model_selection import train_test_split
        from sklearn.preprocessing import StandardScaler
        from sklearn.pipeline import make_pipeline
        from sklearn.linear_model import LogisticRegression
        from sklearn.metrics import accuracy_score, classification_report
        features = ["previous_score", "latest_score", "attempts", "days_since_study", "prerequisite_score"]
        X, y = df[features], df["needs_revision"]
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)
        model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, random_state=42))
        model.fit(X_train, y_train)
        pred = model.predict(X_test)
        st.metric("Demo test accuracy", f"{accuracy_score(y_test, pred):.1%}")
        st.text(classification_report(y_test, pred, zero_division=0))
        st.success("Model trained for demonstration. Do not use these metrics as evidence of real-world educational accuracy.")
