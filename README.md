<div align="center">

# 📚 AI Study Assistant

### 🤖 AI-Powered PDF Learning Assistant using RAG

Upload any PDF and instantly chat with it, generate summaries, quizzes, revision notes, flashcards, and interview questions.

<img src="assets/banner.png" alt="AI Study Assistant Banner" width="100%">

<br>

[![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Web%20App-red?logo=streamlit)](https://streamlit.io/)
[![LangChain](https://img.shields.io/badge/LangChain-Framework-green)](https://python.langchain.com/)
[![FAISS](https://img.shields.io/badge/FAISS-Vector%20DB-orange)](https://github.com/facebookresearch/faiss)
[![Groq](https://img.shields.io/badge/Groq-GPT--OSS%20120B-black)](https://groq.com/)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

</div>

---

# 🚀 Live Demo

🌐 **Live App:**  
https://ai-study-assistant-dinesh.streamlit.app

📂 **GitHub Repository:**  
https://github.com/namburidinesh729-afk/AI-PDF-Chatbot

---

# ✨ Features

- 📄 Upload PDF Documents
- 💬 Chat with your PDF
- 📚 Retrieval-Augmented Generation (RAG)
- 🧠 Semantic Search using FAISS
- 📝 AI-generated Summary
- ❓ Multiple Choice Quiz Generator
- 📒 Revision Notes
- 🧠 Flashcards Generator
- 🎯 Interview Questions Generator
- 📄 Source Page References
- ⬇️ Download Generated Content
- 🔐 Streamlit login, signup, and logout
- 🎙 Voice dictation for PDF questions using Groq Whisper
- ✅ Interactive quiz: one question at a time, A/B/C/D choices, score, explanations, and retry
- 🗂️ Interactive flashcards: show/hide answer, previous/next, and mark for revision
- 📱 Android WebView wrapper project for a downloadable APK

---

# 📸 Screenshots

## 🏠 Home

<img src="https://raw.githubusercontent.com/namburidinesh729-afk/AI-PDF-Chatbot/00aeffdfa3202cde8fde7dcf7aa7822b16b9cb8d/assets/home.png" width="100%">

---

## 💬 Chat with PDF

<img src="https://raw.githubusercontent.com/namburidinesh729-afk/AI-PDF-Chatbot/00aeffdfa3202cde8fde7dcf7aa7822b16b9cb8d/assets/chat.png" width="100%">

---

## 📄 Summary

<img src="https://raw.githubusercontent.com/namburidinesh729-afk/AI-PDF-Chatbot/00aeffdfa3202cde8fde7dcf7aa7822b16b9cb8d/assets/summary.png" width="100%">

---

## ❓ Quiz

<img src="https://raw.githubusercontent.com/namburidinesh729-afk/AI-PDF-Chatbot/00aeffdfa3202cde8fde7dcf7aa7822b16b9cb8d/assets/quiz.png" width="100%">

---

# 🏗 Architecture

```text
                PDF Upload
                     │
                     ▼
              PDF Processing
                     │
                     ▼
              Text Chunking
                     │
                     ▼
     HuggingFace Embeddings
                     │
                     ▼
            FAISS Vector Store
                     │
                     ▼
      Relevant Context Retrieval
                     │
                     ▼
     Groq GPT-OSS 120B Model
                     │
                     ▼
 Chat │ Summary │ Quiz │ Notes │ Flashcards
```

---

# 🛠 Tech Stack

- Python
- Streamlit
- LangChain
- FAISS
- Hugging Face Embeddings
- Groq (GPT-OSS 120B)
- PyPDF2
- dotenv

---

# 📂 Project Structure

```text
AI-PDF-Chatbot/
│
├── assets/
├── core/
├── database/
├── pdf/
├── ui/
├── android/                 # Android APK wrapper and build instructions
├── app.py
├── auth.py                  # Login, signup, and logout
├── requirements.txt
└── README.md
```

---

# ⚙ Installation

```bash
git clone https://github.com/namburidinesh729-afk/AI-PDF-Chatbot.git

cd AI-PDF-Chatbot

python3 -m venv venv

source venv/bin/activate      # macOS/Linux

python -m pip install --upgrade pip

python -m pip install -r requirements.txt

streamlit run app.py
```

On Windows, activate the environment with `venv\Scripts\activate`.

## Fix: `No module named 'bcrypt'`

This error means Streamlit is using a virtual environment that does not yet
have the project dependencies. From the project folder, run:

```bash
source venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```

If it still appears, install the missing package directly in that same active
environment:

```bash
python -m pip install bcrypt==4.2.1
```

---

# 🎙 Voice dictation and privacy

Use **Dictate a question** to record audio, review the transcript, and send it
as a normal PDF question. The recording is sent to Groq only to create the
transcript; it is not committed to this repository. Voice dictation requires:

- an active `GROQ_API_KEY`;
- microphone permission in the browser or Android app; and
- an internet connection.

Use **Record another question** before making the next recording.

---

# 🌐 Deploy to Streamlit Community Cloud

1. Push this repository to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io/) and select **Create app**.
3. Choose the repository, branch `main`, and entry point `app.py`.
4. In **Advanced settings → Secrets**, add:

   ```toml
   GROQ_API_KEY = "your_groq_api_key"
   ```

5. Deploy. Each push to `main` triggers a redeploy.

Never commit `.env`, `.users.json`, or API keys. Streamlit Community Cloud has
ephemeral local storage, so new accounts created with the current JSON user
store can be reset when the app restarts. Use a managed database before relying
on signup accounts in production.

---

# 📱 Build the Android APK

The `android/` folder contains an Android app that opens the deployed Streamlit
application, supports PDF selection, and requests microphone access for voice
dictation. Set `STREAMLIT_APP_URL` in `android/app/build.gradle.kts` to your
deployed Streamlit URL before building an APK in Android Studio.

1. Install Android Studio.
2. Open the `android/` folder as a project.
3. Let Gradle install any requested Android SDK components.
4. Choose **Build → Generate App Bundles or APKs → Generate APKs**.
5. Select **debug** and create the APK.
6. Copy `android/app/build/outputs/apk/debug/app-debug.apk` to an Android phone
   and allow installation from the file manager when Android asks.

The APK is a wrapper for the deployed Streamlit app, so it needs internet for
PDF AI responses and voice transcription. See `android/README.md` for details.

---

# 🔑 Environment Variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
```

`GROQ_API_KEY` is required for chat generation and voice transcription.

---

# 🎯 Future Improvements

- 🌐 OCR Support
- 📚 Multi-PDF Chat
- 🌍 Multi-language Support
- 🔊 Text-to-Speech
- ☁ Cloud Database

---

# 👨‍💻 Author

**Dinesh Namburi**

- GitHub: https://github.com/namburidinesh729-afk

---

## ⭐ If you like this project, don't forget to star the repository!
