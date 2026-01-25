# Lecture Notes AI

Lecture Notes AI is an AI-powered web application that helps students convert lectures, documents, and videos into **structured study material** such as summaries, flashcards, and quizzes. The goal of this project is to reduce the time spent on manual note-taking and improve learning efficiency.

---

## 📌 Project Overview

Students often rely on recorded lectures, PDFs, and documents for studying. However, converting this content into revision-friendly notes is time-consuming and inefficient.

Lecture Notes AI automates this process by:

* Transcribing audio and video lectures
* Extracting text from documents
* Applying NLP techniques to generate summaries
* Creating flashcards and MCQ-based quizzes for self-assessment

---

## ✨ Key Features

* 📁 **Multi-Format Support**: Audio, Video, PDF, and DOCX files
* 🧠 **AI-Based Summarization**: Converts long content into short notes
* 🗂️ **Flashcard Generation**: Helps with quick revision
* ❓ **Quiz Generation**: MCQs to test understanding
* 🔍 **Keyword Extraction**: Highlights important terms
* 🌐 **Web-Based Interface**: Easy to use on desktop and mobile

---

## 🏗️ System Architecture (High Level)

```
User
 ↓
Frontend (React)
 ↓
Backend API (FastAPI)
 ↓
AI Processing (Whisper + NLP Models)
 ↓
Structured Notes / Flashcards / Quiz Output
```

---

## 🛠️ Tech Stack

### Backend

* Python
* FastAPI
* OpenAI Whisper (Speech-to-Text)
* spaCy & Transformers (NLP)
* MoviePy (Video Processing)
* SQLite (Database)

### Frontend

* React.js
* Tailwind CSS

### Development Tools

* Git & GitHub
* Python Virtual Environment
* Node.js & npm

---

## 📂 Project Structure

```
Lecture-Notes-AI/
│
├── backend/
│   ├── app.py
│   ├── services/
│   ├── requirements.txt
│   └── .gitignore
│
├── frontend/
│   ├── src/
│   ├── package.json
│   └── .gitignore
│
├── README.md
└── .gitignore
```

---

## ⚙️ Setup Instructions

### Prerequisites

Make sure the following are installed on your system:

* Python 3.9+
* Node.js (v16+ recommended)
* Git
* FFmpeg (required for audio/video processing)

---

## ▶️ How to Run the Project

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/shahbhavesh1656/Lecture-Notes-AI.git
cd Lecture-Notes-AI
```

---

### 2️⃣ Backend Setup

```bash
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m spacy download en_core_web_sm
uvicorn app:app --reload
```

📍 Backend runs at:

```
http://127.0.0.1:8000
```

You can access API documentation at:

```
http://127.0.0.1:8000/docs
```

---

### 3️⃣ Frontend Setup

Open a new terminal:

```bash
cd frontend
npm install
npm run dev
```

📍 Frontend runs at:

```
http://localhost:5173
```

---

## 🚫 Ignored Files (Best Practice)

The following files/folders are excluded from GitHub using `.gitignore`:

* `venv/` or `.venv/`
* `node_modules/`
* `.env`
* Cache and OS files

This keeps the repository clean and professional.

---

## 📊 Results

* A 30-minute lecture can be processed in a few minutes
* Accurate transcription of technical subjects
* Notes are easy to revise on both desktop and mobile
* Saves significant manual effort for students

---

## ⚠️ Limitations

* Requires good system resources for AI models
* Audio quality affects transcription accuracy
* Large files are processed in chunks
* Internet connection is required

---

## 🔮 Future Enhancements

* Live lecture transcription
* Direct YouTube video processing
* User authentication and dashboards
* Multi-language support
* Cloud deployment

---

## 👨‍🎓 Author

**Bhavesh Shah**
BSc IT Student
Model College

---

## 🔗 GitHub Repository

[https://github.com/shahbhavesh1656/Lecture-Notes-AI](https://github.com/shahbhavesh1656/Lecture-Notes-AI)

---

## 📜 License

This project is developed for academic and learning purposes.

## 📸 Application Screenshots

### 🏠 Main Interface
![Main Interface](screenshots/interface.png)

### 📤 File Upload
![File Upload](screenshots/upload-files.png)

### ⏳ Processing Content
![Processing](screenshots/processing.png)

### 📝 Generated Summary
![Summary](screenshots/summary.png)

### 🧠 Flashcards Generation
![Flashcards](screenshots/flashcards.png)

### 📜 Transcript View
![Transcript](screenshots/transcript.png)

### ❓ MCQ / Quiz Generation
![MCQ Generation](screenshots/mcq.png)
