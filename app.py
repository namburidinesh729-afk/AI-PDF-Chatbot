from utils.downloads import show_download_buttons
import streamlit as st
from pdf.pdf_processor import process_uploaded_pdf
from database.vector_store import (
    create_vector_store,
    load_vector_store
)
from core.chatbot import ask_groq
from core.summary import generate_summary
from core.quiz import generate_quiz, quiz_to_markdown
from core.notes import generate_notes
from core.flashcards import generate_flashcards, flashcards_to_markdown
from core.interview import generate_interview_questions
from core.transcription import transcribe_audio
from utils.export_pdf import create_pdf
from utils.export_docx import create_docx
from auth import check_auth, logout
import hashlib

st.set_page_config(
    page_title="AI Study Assistant",
    page_icon="📚",
    layout="wide"
)

if not check_auth():
    st.stop()
# ------------------------------------
# Session State
# ------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []
    st.session_state.chat_history = []
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []    
if "db" not in st.session_state:
    st.session_state.db = None
if "summary" not in st.session_state:
    st.session_state.summary = None
if "quiz" not in st.session_state:
    st.session_state.quiz = None
if "notes" not in st.session_state:
    st.session_state.notes = None
if "flashcards" not in st.session_state:
    st.session_state.flashcards = None
if "interview" not in st.session_state:
    st.session_state.interview = None  
if "pdf_count" not in st.session_state:
    st.session_state.pdf_count = 0
if "last_uploaded_file" not in st.session_state:
    st.session_state.last_uploaded_file = ""      
if "voice_recorder_id" not in st.session_state:
    st.session_state.voice_recorder_id = 0
if "quiz_index" not in st.session_state:
    st.session_state.quiz_index = 0
if "quiz_submitted" not in st.session_state:
    st.session_state.quiz_submitted = False
if "quiz_attempt" not in st.session_state:
    st.session_state.quiz_attempt = 0
if "flashcard_index" not in st.session_state:
    st.session_state.flashcard_index = 0
if "flashcard_show_answer" not in st.session_state:
    st.session_state.flashcard_show_answer = False
if "flashcard_revision" not in st.session_state:
    st.session_state.flashcard_revision = []
if not isinstance(st.session_state.flashcard_revision, list):
    st.session_state.flashcard_revision = []
if st.session_state.quiz is not None and not isinstance(st.session_state.quiz, list):
    st.session_state.quiz = None
if st.session_state.flashcards is not None and not isinstance(st.session_state.flashcards, list):
    st.session_state.flashcards = None
# ------------------------------------
# Hero Banner
# ------------------------------------
st.markdown("""
<div style="
padding:30px;
border-radius:15px;
background:linear-gradient(90deg,#0f172a,#1e3a8a);
color:white;
text-align:center;
">
<h1>📚 AI Study Assistant</h1>
<h3>Powered by Groq • LangChain • FAISS</h3>
<p>
Chat with Multiple PDFs using AI
</p>
</div>
""", unsafe_allow_html=True)
st.markdown("### ✨ What can you do?")
feature1, feature2, feature3 = st.columns(3)
with feature1:
    st.info("""
📄 **Upload PDFs**
Process one or multiple PDF documents.
""")
with feature2:
    st.info("""
🤖 **Ask Questions**
Chat naturally with your documents.
""")
with feature3:
    st.info("""
🧠 **AI Study Tools**
Summary, Quiz, Notes, Flashcards & Interview Questions.
""")
st.markdown("## 📊 Dashboard")
dashboard_col1, dashboard_col2, dashboard_col3, dashboard_col4 = st.columns(4)
with dashboard_col1:
    if st.session_state.db:
        st.metric(
            "📚 PDFs",
            st.session_state.pdf_count
        )
    else:
        st.metric(
            "📚 PDFs",
            0
        )
with dashboard_col2:
    user_questions = sum(
        1
        for msg in st.session_state.messages
        if msg["role"] == "user"
    )
    st.metric("💬 Questions Asked", user_questions)
with dashboard_col3:
    st.metric(
        "🧠 Model",
        "GPT-OSS 120B"
    )
with dashboard_col4:
    st.metric(
        "⚡ Status",
        "Ready" if st.session_state.db else "Waiting"
    )    
st.markdown("### 🚀 Features")
feature_col1, feature_col2 = st.columns(2)
with feature_col1:
    st.success("💬 Ask Questions")
    st.success("📄 Generate Summary")
    st.success("❓ Generate Quiz")
    st.success("📝 Generate Notes")
with feature_col2:
    st.success("🧠 Generate Flashcards")
    st.success("🎯 Interview Questions")
    st.success("📚 Source References")
    st.success("⬇ Download Results")
# ------------------------------------
# Sidebar
# ------------------------------------
with st.sidebar:
    if st.button("🚪 Logout", use_container_width=True):
        logout()
    st.divider()
    st.header("📂 Upload PDF")
    uploaded_files = st.file_uploader(
        "Choose PDF files",
        type=["pdf"],
        accept_multiple_files=True
    )
    if uploaded_files:
        st.markdown("### 📄 Uploaded Files")
        for uploaded_file in uploaded_files:
            st.write(f"**📄 {uploaded_file.name}**")
            st.caption(
                f"Size: {round(uploaded_file.size/(1024*1024),2)} MB"
        )
        st.success(f"✅ {len(uploaded_files)} PDF(s) Ready for Processing")
        if st.button("Process PDF"):
            with st.spinner(
                "📄 Reading PDFs...\n\n"
                "🧠 Creating embeddings...\n\n"
                "⚡ Building AI knowledge base..."
            ):
                all_chunks = []
                for uploaded_file in uploaded_files:
                    chunks = process_uploaded_pdf(uploaded_file)
                    all_chunks.extend(chunks)
                create_vector_store(all_chunks)
                st.session_state.db = load_vector_store()
                st.session_state.pdf_count = len(uploaded_files)
                st.session_state.last_uploaded_file = ", ".join(
                    [pdf.name for pdf in uploaded_files]
                )
                st.session_state.summary = None
                st.session_state.quiz = None
                st.session_state.notes = None
                st.session_state.flashcards = None
                st.session_state.interview = None
                st.session_state.messages = []
                st.session_state.chat_history = []
                st.session_state.quiz_index = 0
                st.session_state.quiz_submitted = False
                st.session_state.flashcard_index = 0
                st.session_state.flashcard_show_answer = False
                st.session_state.flashcard_revision = []
            st.success(f"""
        ### ✅ Processing Complete
        📚 **{len(uploaded_files)} PDF(s) processed successfully!**
        Your AI Study Assistant is ready.
        You can now:
        • 💬 Chat with your PDFs
        • 📄 Generate Summary
        • ❓ Generate Quiz
        • 📝 Generate Notes
        • 🧠 Generate Flashcards
        • 🎯 Interview Questions
        """)
            st.balloons()
    st.divider()
    if st.button("🗑 Clear Chat"):
        st.session_state.messages = []
        st.session_state.chat_history = []
        st.rerun()
    st.divider()
    st.subheader("⚙️ System Information")
    st.info("🧠 Embedding\n\nall-MiniLM-L6-v2")
    st.info("🗂️ Vector Database\n\nFAISS")
    st.info("🤖 AI Model\n\nGPT-OSS 120B")
    st.divider()
    st.subheader("📚 AI Features")
    summary_btn = st.button("📄 Generate Summary")
    quiz_btn = st.button("❓ Generate Quiz")
    notes_btn = st.button("📝 Generate Notes")
    flashcards_btn = st.button("🧠 Generate Flashcards")
    interview_btn = st.button("🎯 Interview Questions")
    if st.session_state.db is None:
        st.info("👈 Upload a PDF from the sidebar and click 'Process PDF' to begin.")
    # ------------------------------------
# AI Features
# ------------------------------------
if st.session_state.db is not None:
    docs = st.session_state.db.similarity_search(
        "entire document",
        k=10
    )
    context = "\n\n".join(
        doc.page_content
        for doc in docs
    )
    # ---------------- Summary ----------------
    if summary_btn:
        with st.spinner("📄 Generating Summary..."):
            try:
                st.session_state.summary = generate_summary(context)
            except Exception as e:
                st.error(
                    f"❌ {e}"
                )
                st.stop()
    
    # ---------------- Quiz ----------------
    if quiz_btn:
        with st.spinner("Generating Quiz..."):
            try:
                st.session_state.quiz = generate_quiz(context)
                st.session_state.quiz_index = 0
                st.session_state.quiz_submitted = False
                st.session_state.quiz_attempt += 1
            except Exception as e:
                st.error(
                    f"❌ {e}"
                )
                st.stop()
      
    # ---------------- Notes ----------------
    if notes_btn:
        with st.spinner("Generating Notes..."):
            try:
                st.session_state.notes = generate_notes(context)
            except Exception as e:
                st.error(
                    f"❌ {e}"
                )
                st.stop()
       
    # ---------------- Flashcards ----------------
    if flashcards_btn:
        with st.spinner("Generating Flashcards..."):
            try:
                st.session_state.flashcards = generate_flashcards(context)
                st.session_state.flashcard_index = 0
                st.session_state.flashcard_show_answer = False
                st.session_state.flashcard_revision = []
            except Exception as e:
                st.error(
                    f"❌ {e}"
                )
                st.stop()
   
    # ---------------- Interview ----------------
    if interview_btn:
        with st.spinner("Generating Interview Questions..."):
            try:
                st.session_state.interview = generate_interview_questions(context)
            except Exception as e:
                st.error(
                    f"❌ {e}"
                )
                st.stop()
st.divider()

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📄 Summary",
    "❓ Quiz",
    "📝 Notes",
    "🧠 Flashcards",
    "🎯 Interview"
])

with tab1:
    if st.session_state.summary:
        st.write(st.session_state.summary)
        show_download_buttons(
            st.session_state.summary,
            "summary"
        )
    else:
        st.info(
            "📄 Generate a summary from the sidebar to view it here."
        )

with tab2:
    if st.session_state.quiz:
        quiz = st.session_state.quiz
        quiz_index = st.session_state.quiz_index
        attempt = st.session_state.quiz_attempt

        if not st.session_state.quiz_submitted:
            item = quiz[quiz_index]
            st.caption(f"Question {quiz_index + 1} of {len(quiz)}")
            st.progress((quiz_index + 1) / len(quiz))
            st.subheader(item["question"])
            st.radio(
                "Choose one answer",
                options=["A", "B", "C", "D"],
                format_func=lambda option: f"{option}. {item['options'][option]}",
                key=f"quiz_choice_{attempt}_{quiz_index}",
            )
            previous, next_question, submit = st.columns(3)
            with previous:
                if st.button("← Previous", key="quiz_previous", disabled=quiz_index == 0, use_container_width=True):
                    st.session_state.quiz_index -= 1
                    st.rerun()
            with next_question:
                if st.button("Next →", key="quiz_next", disabled=quiz_index == len(quiz) - 1, use_container_width=True):
                    st.session_state.quiz_index += 1
                    st.rerun()
            with submit:
                if st.button("Submit quiz", key="quiz_submit", use_container_width=True):
                    st.session_state.quiz_submitted = True
                    st.rerun()
        else:
            answers = [
                st.session_state.get(f"quiz_choice_{attempt}_{index}")
                for index in range(len(quiz))
            ]
            score = sum(answer == item["answer"] for answer, item in zip(answers, quiz))
            st.success(f"Your score: {score}/{len(quiz)}")
            for number, (answer, item) in enumerate(zip(answers, quiz), start=1):
                correct = answer == item["answer"]
                status = "✅ Correct" if correct else f"❌ Your answer: {answer or 'Not answered'}"
                with st.expander(f"Question {number} — {status}"):
                    st.markdown(f"**{item['question']}**")
                    for option, text in item["options"].items():
                        st.write(f"{option}. {text}")
                    st.info(f"Correct answer: {item['answer']}")
                    st.write(item.get("explanation", ""))
            if st.button("↻ Retry quiz", key="quiz_retry", use_container_width=True):
                st.session_state.quiz_index = 0
                st.session_state.quiz_submitted = False
                st.session_state.quiz_attempt += 1
                st.rerun()
            show_download_buttons(quiz_to_markdown(quiz), "quiz")
    else:
        st.info(
            "❓ Generate a quiz from the sidebar to view it here."
        )

with tab3:
    if st.session_state.notes:
        st.write(st.session_state.notes)
        show_download_buttons(
            st.session_state.notes,
            "notes"
        )
    else:
        st.info(
            "📝 Generate notes from the sidebar to view them here."
        )

with tab4:
    if st.session_state.flashcards:
        flashcards = st.session_state.flashcards
        flashcard_index = st.session_state.flashcard_index
        card = flashcards[flashcard_index]
        marked_for_revision = flashcard_index in st.session_state.flashcard_revision

        st.caption(f"Flashcard {flashcard_index + 1} of {len(flashcards)} · Marked for revision: {len(st.session_state.flashcard_revision)}")
        st.progress((flashcard_index + 1) / len(flashcards))
        st.subheader("Front")
        st.info(card["front"])

        if st.session_state.flashcard_show_answer:
            st.subheader("Back")
            st.success(card["back"])
            if st.button("Hide answer", key="flashcard_hide_answer_button", use_container_width=True):
                st.session_state.flashcard_show_answer = False
                st.rerun()
        elif st.button("Show answer", key="flashcard_show_answer_button", use_container_width=True):
            st.session_state.flashcard_show_answer = True
            st.rerun()

        previous, revision, next_card = st.columns(3)
        with previous:
            if st.button("← Previous", key="flashcard_previous", disabled=flashcard_index == 0, use_container_width=True):
                st.session_state.flashcard_index -= 1
                st.session_state.flashcard_show_answer = False
                st.rerun()
        with revision:
            revision_label = "✓ Marked" if marked_for_revision else "☆ Mark for revision"
            if st.button(revision_label, key="flashcard_revision_toggle", use_container_width=True):
                if marked_for_revision:
                    st.session_state.flashcard_revision.remove(flashcard_index)
                else:
                    st.session_state.flashcard_revision.append(flashcard_index)
                st.rerun()
        with next_card:
            if st.button("Next →", key="flashcard_next", disabled=flashcard_index == len(flashcards) - 1, use_container_width=True):
                st.session_state.flashcard_index += 1
                st.session_state.flashcard_show_answer = False
                st.rerun()

        show_download_buttons(flashcards_to_markdown(flashcards), "flashcards")
    else:
        st.info(
            "🧠 Generate flashcards from the sidebar to view them here."
        )

with tab5:
    if st.session_state.interview:
        st.write(st.session_state.interview)
        show_download_buttons(
            st.session_state.interview,
            "interview_questions"
        )
    else:
        st.info(
            "🎯 Generate interview questions from the sidebar to view them here."
        ) 
    # ------------------------------------
# Chat with PDF
# ------------------------------------
if st.session_state.db is not None:
    st.divider()
    st.header("🤖 AI Tutor")
    st.caption(
        "Ask questions naturally. The AI will answer using information from your uploaded documents."
    )
    if st.button("🎙 Record another question", use_container_width=True):
        st.session_state.voice_recorder_id += 1
        st.session_state.pop("last_voice_audio", None)
        st.rerun()
    voice_audio = st.audio_input(
        "🎙 Dictate a question",
        help="Record your question. It will be transcribed and placed in the chat box.",
        key=f"voice_audio_{st.session_state.voice_recorder_id}",
    )
    if voice_audio:
        audio_hash = hashlib.sha256(voice_audio.getvalue()).hexdigest()
        if st.session_state.get("last_voice_audio") != audio_hash:
            with st.spinner("🎙 Transcribing your question..."):
                try:
                    transcript = transcribe_audio(voice_audio)
                    if transcript:
                        st.session_state.chat_question = transcript
                        st.session_state.last_voice_audio = audio_hash
                        st.success("Dictation is ready in the chat box. Review it, then press Enter to send.")
                    else:
                        st.warning("No speech was detected. Please record your question again.")
                except Exception as error:
                    st.error(f"Voice dictation could not be completed: {error}")
    question = st.chat_input(
        "💬 Ask any question about your uploaded documents...",
        key="chat_question",
    )
    if question:
        # Store User Message
        st.session_state.messages.append(
            {
                "role": "user",
                "content": question
            }
        )
        docs = st.session_state.db.max_marginal_relevance_search(
            question,
            k=5,
            fetch_k=15
        )
        context = "\n\n".join(
            doc.page_content
            for doc in docs
        )
        with st.spinner("🤖 AI is thinking..."):
            try:
                history = "\n".join(st.session_state.chat_history)
                answer = ask_groq(
                    context,
                    question,
                    history
                )
            except Exception as e:
                st.error(
                    f"❌ Groq Error:\n\n{e}"
                )
                st.stop()
        sources = []
        for doc in docs:
            source = doc.metadata.get("source", "Unknown PDF")
            page = doc.metadata.get("page", "Unknown")
            item = f"📄 {source} — Page {page}"
            if item not in sources:
                sources.append(item)
        answer += "\n\n---"
        answer += "\n### 📚 Sources\n"
        for item in sources:
            answer += f"\n• {item}"
        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": answer
            }
        )
        st.session_state.chat_history.append(
            f"User: {question}"
        )
        st.session_state.chat_history.append(
            f"Assistant: {answer}"
        )
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])    
st.divider()
st.caption(
    "🚀 Built by Dinesh Namburi | Powered by Streamlit • LangChain • FAISS • Hugging Face • Groq (GPT-OSS 120B)"
)
