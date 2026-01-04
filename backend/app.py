"""
Lecture Notes AI - FastAPI Backend
Handles audio, PDF, DOCX, video, and YouTube processing,
with NLP, flashcard, quiz generation, and database storage.
"""

import logging
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import JSONResponse
import uvicorn
from datetime import datetime
import uuid
import os

# ---------------------
# Import services
# ---------------------
from services.audio_processor import AudioProcessor
from services.pdf_processor import PDFProcessor
from services.doc_processor import DOCXProcessor
from services.video_processor import VideoProcessor
from services.youtube_processor import YouTubeProcessor
from services.nlp_processor import NLPProcessor
from services.flashcard_generator import FlashcardGenerator
from services.quiz_generator import QuizGenerator
from models.database import Database

# ---------------------
# Logging
# ---------------------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ---------------------
# FastAPI app
# ---------------------
app = FastAPI(title="Lecture Notes AI", version="1.0")

# ---------------------
# Initialize services
# ---------------------
logger.info("Initializing services...")

audio_processor = AudioProcessor()
pdf_processor = PDFProcessor()
docx_processor = DOCXProcessor()
video_processor = VideoProcessor()
youtube_processor = YouTubeProcessor()
nlp_processor = NLPProcessor()
flashcard_generator = FlashcardGenerator()
quiz_generator = QuizGenerator()
database = Database()
database.create_tables()

logger.info("All services initialized successfully")

# ---------------------
# API Endpoints
# ---------------------
@app.get("/")
def root():
    return {"message": "Lecture Notes AI API is running. Visit /docs for Swagger UI."}


@app.post("/process")
async def process_lecture(
    file: UploadFile = File(None),
    youtube_url: str = Form(None)
):
    """
    Process uploaded lecture content (audio, PDF, DOCX, video) or YouTube link.
    Returns JSON with transcript, summary, keywords, flashcards, quiz, and difficulty analysis.
    """
    result = {}

    try:
        if youtube_url:
            logger.info(f"Processing YouTube URL: {youtube_url}")
            # Download YouTube audio to temp_audio.wav
            temp_audio_path = youtube_processor.transcribe_from_url(youtube_url)
            transcript = audio_processor.transcribe_audio(temp_audio_path)
            filename = youtube_url

        elif file:
            ext = file.filename.split('.')[-1].lower()
            contents = await file.read()
            temp_file = f"temp.{ext}"

            with open(temp_file, "wb") as f:
                f.write(contents)

            if ext in ["mp3", "wav", "m4a"]:
                transcript = audio_processor.transcribe_audio(temp_file)
            elif ext == "pdf":
                transcript = pdf_processor.extract_text(temp_file)
            elif ext == "docx":
                transcript = docx_processor.extract_text(temp_file)
            elif ext in ["mp4", "mkv", "mov"]:
                transcript = video_processor.transcribe_video(temp_file)
            else:
                return JSONResponse({"error": "Unsupported file type"}, status_code=400)

            filename = file.filename

        else:
            return JSONResponse({"error": "No file or YouTube URL provided"}, status_code=400)

        # ---------------------
        # NLP processing
        # ---------------------
        cleaned = nlp_processor.clean_transcript(transcript)
        try:
            summary = nlp_processor.generate_summary(cleaned)
        except Exception as e:
            logger.error(f"Error generating summary: {e}")
            summary = "Summary could not be generated due to text length or model limits."

        keywords = nlp_processor.extract_keywords(cleaned)
        structured_notes = nlp_processor.structure_notes(cleaned, keywords)
        difficulty = nlp_processor.analyze_difficulty(cleaned)
        flashcards = flashcard_generator.generate_flashcards(cleaned, keywords)
        quiz = quiz_generator.generate_quiz(cleaned, keywords)

        # ---------------------
        # Store in database
        # ---------------------
        session_id = str(uuid.uuid4())
        database.save_result(session_id, {
            "filename": filename,
            "transcript": cleaned,
            "raw_transcript": transcript,
            "summary": summary,
            "keywords": keywords,
            "structured_notes": structured_notes,
            "flashcards": flashcards,
            "quiz": quiz,
            "difficulty": difficulty,
            "timestamp": str(datetime.now())
        })

        # ---------------------
        # Return JSON
        # ---------------------
        result = {
            "session_id": session_id,
            "filename": filename,
            "transcript": cleaned,
            "summary": summary,
            "keywords": keywords,
            "structured_notes": structured_notes,
            "flashcards": flashcards,
            "quiz": quiz,
            "difficulty": difficulty
        }

        # Cleanup temporary files
        if file:
            os.remove(temp_file)
        if youtube_url:
            os.remove(temp_audio_path)

    except Exception as e:
        logger.error(f"Error processing lecture: {str(e)}")
        return JSONResponse({"error": str(e)}, status_code=500)

    return result


# ---------------------
# Run server
# ---------------------
if __name__ == "__main__":
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)
