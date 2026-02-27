import streamlit as st
from utils.quiz_engine import generate_quiz
from utils.summarize import summarize_text
from utils.ai_engine import ask_ai
from datetime import datetime


# --- PAGE CONFIG ---
st.set_page_config(
    page_title="Your AI Study Buddy",
    page_icon="📘",
    layout="centered"
)

# --- SESSION STATE (CHAT HISTORY) ---
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "active_chat" not in st.session_state:
    st.session_state.active_chat = None

# --- STYLING ---
st.markdown(
    """
    <style>
    /* === GLOBAL APP STYLE === */
    .stApp {
        background: radial-gradient(circle at top,
            rgba(76, 201, 240, 0.25),
            #0a1f44 55%);
        color: #ffffff;
        transition: background 0.9s ease-in-out;
    }

    h1, h2, h3, h4, h5, h6, p, label {
        color: #ffffff !important;
    }

    textarea, input {
        background-color: #162f5f !important;
        color: #ffffff !important;
        border-radius: 8px;
        border: 1px solid rgba(255,255,255,0.12);
    }

    .stButton > button {
        background-color: #1f6feb;
        color: white;
        border-radius: 8px;
        padding: 0.4em 1em;
        font-weight: bold;
        width: 100%;
        border: none;
    }
/* === STREAMLIT TOP BAR === */
    header[data-testid="stHeader"] {
        background: linear-gradient(135deg, #0a1f44, #102a56) !important;
    }

    /* Deploy text + icons */
    header[data-testid="stHeader"] * {
        color: #ffffff !important;
    }

    /* Remove bottom shadow/border */
    header[data-testid="stHeader"] {
        box-shadow: none !important;
        border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    }
    /* === SIDEBAR (CHAT HISTORY) === */

    section[data-testid="stSidebar"] {
        background: radial-gradient(circle at top,
            rgba(76, 201, 240, 0.18),
            #081a3a 65%);
        border-right: 1px solid rgba(255,255,255,0.08);
    }

    /* Sidebar content spacing */
    section[data-testid="stSidebar"] > div {
        padding-top: 1rem;
    }

    /* Sidebar text */
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] label {
        color: #ffffff !important;
    }

    /* Sidebar buttons (chat items) */
    section[data-testid="stSidebar"] .stButton > button {
        background: rgba(255,255,255,0.08);
        border: 1px solid rgba(255,255,255,0.12);
        text-align: left;
        transition: background 0.25s ease;
    }

    section[data-testid="stSidebar"] .stButton > button:hover {
        background: rgba(255,255,255,0.18);
    }

    /* === TAB BASE (WIDTH UNCHANGED) === */
    div[data-baseweb="tab-list"] {
        gap: 0.5rem;
    }

    button[data-baseweb="tab"] {
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
        font-weight: 600;
        width: 100%;
        color: #dbe7ff;
    }

    button[data-baseweb="tab"][aria-selected="true"] {
        color: #ffffff;
        border-bottom: none !important;
    }

    /* === PAGE COLOR PER TAB === */

    body:has(button[data-baseweb="tab"]:nth-child(1)[aria-selected="true"]) .stApp,
    body:has(button[data-baseweb="tab"]:nth-child(1)[aria-selected="true"]) section[data-testid="stSidebar"] {
        background: radial-gradient(circle at top,
            rgba(76, 201, 240, 0.30),
            #0a1f44 55%);
    }

    body:has(button[data-baseweb="tab"]:nth-child(2)[aria-selected="true"]) .stApp,
    body:has(button[data-baseweb="tab"]:nth-child(2)[aria-selected="true"]) section[data-testid="stSidebar"] {
        background: radial-gradient(circle at top,
            rgba(128, 237, 153, 0.30),
            #0a1f44 55%);
    }

    body:has(button[data-baseweb="tab"]:nth-child(3)[aria-selected="true"]) .stApp,
    body:has(button[data-baseweb="tab"]:nth-child(3)[aria-selected="true"]) section[data-testid="stSidebar"] {
        background: radial-gradient(circle at top,
            rgba(255, 209, 102, 0.30),
            #0a1f44 55%);
    }

    body:has(button[data-baseweb="tab"]:nth-child(4)[aria-selected="true"]) .stApp,
    body:has(button[data-baseweb="tab"]:nth-child(4)[aria-selected="true"]) section[data-testid="stSidebar"] {
        background: radial-gradient(circle at top,
            rgba(205, 180, 219, 0.30),
            #0a1f44 55%);
    }

    body:has(button[data-baseweb="tab"]:nth-child(5)[aria-selected="true"]) .stApp,
    body:has(button[data-baseweb="tab"]:nth-child(5)[aria-selected="true"]) section[data-testid="stSidebar"] {
        background: radial-gradient(circle at top,
            rgba(255, 175, 204, 0.30),
            #0a1f44 55%);
    }

    </style>
    """,
    unsafe_allow_html=True
)

# --- SIDEBAR: CHAT HISTORY ---
with st.sidebar:
    st.markdown("## 🗂 Chat History")
    search_query=st.text_input(
        "🔍 Search chats",
        placeholder = "Type keyword..."
    ).lower()

    if not st.session_state.chat_history:
        st.info("No chats yet.")
    else:
        # Newest chats on top
        for idx in reversed(range(len(st.session_state.chat_history))):
            chat = st.session_state.chat_history[idx]

            searchable_text = f"{chat.get('question','')} {chat.get('type','')}".lower()
            if search_query and search_query not in searchable_text:
                continue

            label = (
                f"**{chat.get('type', 'Chat')}**:\n"
                f"{chat.get('preview', chat.get('question', '')[:30])}...\n"
                f"🕒 {chat.get('time', '')}"
            )

            if st.button(label, key=f"open_chat_{idx}"):
                st.session_state.active_chat = idx
                st.rerun()

    st.markdown("---")
    if st.button("🧹 Clear All History"):
        st.session_state.chat_history.clear()
        st.session_state.active_chat = None
        st.rerun()

# --- TITLE ---
st.title("📘 Your AI Study Buddy")
st.caption("Learn. Revise. Practice. Smarter ✨")

# --- CHAT DETAIL VIEW ---
if st.session_state.active_chat is not None:
    chat = st.session_state.chat_history[st.session_state.active_chat]

    col1, col2 = st.columns([6, 1])

    with col1:
        if st.button("⬅ Back"):
            st.session_state.active_chat = None
            st.rerun()

    with col2:
        if st.button("🗑 Delete"):
            st.session_state.chat_history.pop(st.session_state.active_chat)
            st.session_state.active_chat = None
            st.rerun()

    st.markdown("---")
    st.markdown(f"### 💬 {chat['type']}")
    st.markdown(f"**Question:** {chat['question']}")
    st.markdown("---")
    st.markdown(f"**Answer:**\n\n{chat['answer']}")

    # Small date & time at bottom only
    st.markdown(
        f"<p style='font-size:11px; color:#9aa4b2; text-align:right;'>"
        f"{chat['time']}</p>",
        unsafe_allow_html=True
    )

    st.stop()
# --- TABS ---
tab1, tab2, tab3, tab4 = st.tabs(
    ["📖 Explain Topic", "📝 Study From Notes", "🧠 Quiz Generator", "📚 Summarize"]
)

# --- TAB 1: EXPLAIN TOPIC ---
with tab1:
    topic = st.text_input("Enter any topic or question:")
    if st.button("Explain"):
        if topic.strip():
            with st.spinner("Thinking..."):
                prompt = f"Explain the topic '{topic}' in simple, student-friendly language with examples."
                answer = ask_ai(prompt)
                st.success("Explanation")
                st.write(answer)

                new_chat={
                    "type": "Explanation",
                    "question": topic,
                    "answer": answer,
                    "time": datetime.now().strftime("%d %b %Y, %I:%M %p")
                }
                if (
                    not st.session_state.chat_history or
                    st.session_state.chat_history[0]["question"] != topic
                ):
                    st.session_state.chat_history.insert(0, new_chat)
        else:
            st.warning("Please enter a topic")

# --- TAB 2: STUDY FROM NOTES ---
with tab2:
    notes = st.text_area("Paste your notes here:", height=200)
    question = st.text_input("Ask a question from the notes:")

    if st.button("Study"):
        if notes.strip() and question.strip():
            with st.spinner("Analyzing your notes..."):
                prompt = (
                    "Based only on the following notes, answer the question clearly and concisely.\n\n"
                    f"Notes:\n{notes}\n\nQuestion: {question}"
                )
                answer = ask_ai(prompt)
                st.success("Answer")
                st.write(answer)

                new_chat = {
                    "type": "Notes",
                    "question": question,
                    "answer": answer,
                    "time": datetime.now().strftime("%d %b %Y, %I:%M %p")
                }

                if (
                    not st.session_state.chat_history or
                    st.session_state.chat_history[0]["question"] != question
                ):
                    st.session_state.chat_history.insert(0, new_chat)
        else:
            st.warning("Please provide both notes and a question")

# --- TAB 3: QUIZ GENERATOR ---
with tab3:
    st.subheader("📝 Take a Quiz")

    quiz_topic = st.text_input("Enter any topic (any subject):")
    quiz_notes = st.text_area(
        "Optional: Paste notes (quiz will be based on this if provided)",
        height=150
    )

    num_q = st.number_input(
        "Enter number of questions you want:",
        min_value=1,
        max_value=20,
        value=5
    )

    # --- SESSION STATE ---
    if "quiz_data" not in st.session_state:
        st.session_state.quiz_data = None
        st.session_state.user_answers = {}
        st.session_state.quiz_submitted = False

    # --- GENERATE QUIZ ---
    if st.button("Generate Quiz"):
        base = quiz_notes.strip() if quiz_notes.strip() else quiz_topic.strip()

        if not base:
            st.warning("⚠️ Please enter a topic or notes.")
        else:
            # Validate ONLY when notes are provided
            if quiz_notes.strip():
                word_count = len(quiz_notes.split())
                max_q = max(1, word_count // 45)

                if num_q > max_q:
                    st.error(
                        f"❌ Not enough content.\n\n"
                        f"📄 Words in notes: {word_count}\n"
                        f"✅ Recommended questions: up to {max_q}"
                    )
                    st.stop()

            with st.spinner("Creating your quiz..."):
                questions = generate_quiz(base, num_q, ask_ai)

            if len(questions) < num_q:
                st.error("❌ Unable to generate enough questions. Try again.")
            else:
                st.session_state.quiz_data = questions
                st.session_state.user_answers = {}
                st.session_state.quiz_submitted = False
                st.success(f"✅ {num_q} questions generated successfully!")

    # --- DISPLAY QUIZ ---
    if st.session_state.quiz_data:
        st.markdown("---")

        for i, q in enumerate(st.session_state.quiz_data):
            st.markdown(f"### Q{i+1}. {q['question']}")

            choice = st.radio(
                "Choose one option:",
                q["options"],
                key=f"q_{i}"
            )
            st.session_state.user_answers[i] = choice

        # --- SUBMIT ---
        if st.button("Submit Quiz"):
            score = 0
            total = len(st.session_state.quiz_data)

            for i, q in enumerate(st.session_state.quiz_data):
                correct_option = q["options"][ord(q["correct"]) - 65]
                if st.session_state.user_answers.get(i) == correct_option:
                    score += 1

            st.markdown("---")
            st.subheader(f"📊 Your Score: {score} / {total}")

            if score == total:
                st.success("🌟 Outstanding! Perfect score!")
            elif score >= total * 0.6:
                st.info("👍 Good job! Keep revising.")
            else:
                st.warning("💡 Needs improvement. Practice more!")

            with st.expander("✅ Review Answers"):
                for i, q in enumerate(st.session_state.quiz_data):
                    correct_option = q["options"][ord(q["correct"]) - 65]
                    user_option = st.session_state.user_answers.get(i)
                    status = "✅ Correct" if user_option == correct_option else "❌ Incorrect"

                    st.markdown(
                        f"""
                        **Q{i+1}. {q['question']}**  
                        🧠 Your Answer: {user_option}  
                        ✔ Correct Answer: {correct_option}  
                        Result: {status}
                        """
                    )

    if st.session_state.quiz_data:
        quiz_text = ""
        for i, q in enumerate(st.session_state.quiz_data, 1):
            quiz_text += f"Q{i}. {q['question']}\n"
            for opt in q["options"]:
                quiz_text += f"   - {opt}\n"
            correct = q["options"][ord(q["correct"]) - 65]
            quiz_text += f"Answer: {correct}\n\n"

        st.download_button(
            label="⬇ Download Quiz for Revision",
            data=quiz_text,
            file_name="quiz_revision.txt",
            mime="text/plain"
        )

# --- TAB 4: SUMMARIZE ---
with tab4:
    st.subheader("📚 Summarize Notes or Topic")

    summary_input = st.text_area(
        "Enter topic or paste notes to summarize:",
        height=200
    )

    # --- SESSION STATE ---
    if "summary_result" not in st.session_state:
        st.session_state.summary_result = None
        st.session_state.clean_summary = None

    if st.button("Summarize"):
        if not summary_input.strip():
            st.warning("⚠️ Please enter some content.")
        else:
            with st.spinner("Summarizing..."):
                raw_summary = summarize_text(summary_input)

                # CLEAN MARKDOWN SYMBOLS
                clean_summary = raw_summary.replace("**", "")
                clean_summary = clean_summary.replace("* ", "")
                clean_summary = clean_summary.strip()

                st.session_state.summary_result = raw_summary
                st.session_state.clean_summary = clean_summary

    # --- DISPLAY SUMMARY ---
    if st.session_state.summary_result:
        st.markdown("### ✨ Summary")
        st.write(st.session_state.summary_result)

        st.download_button(
            label="⬇ Download Clean Summary",
            data=st.session_state.clean_summary,
            file_name="summary_notes.txt",
            mime="text/plain"
        )
