"""
Lecture Notes AI - FastAPI Backend
Handles audio, PDF, DOCX, video, and YouTube processing,
with NLP, flashcard, quiz generation, and database storage.
"""

import logging
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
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
app = FastAPI(title="Lecture Notes AI", version="2.0")

# ---------------------
# CORS Configuration - ALLOW REACT FRONTEND
# ---------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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
    return {
        "message": "Lecture Notes AI API v2.0",
        "status": "running",
        "docs": "/docs"
    }

@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": str(datetime.now())}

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
    temp_file = None
    temp_audio_path = None

    try:
        if youtube_url:
            logger.info(f"Processing YouTube URL: {youtube_url}")
            try:
                # Download YouTube audio
                temp_audio_path = youtube_processor.transcribe_from_url(youtube_url)
                transcript = audio_processor.transcribe_audio(temp_audio_path)
                filename = youtube_url
            except Exception as e:
                logger.error(f"YouTube processing error: {e}")
                return JSONResponse(
                    {"error": f"YouTube processing failed: {str(e)}"}, 
                    status_code=400
                )

        elif file:
            ext = file.filename.split('.')[-1].lower()
            contents = await file.read()
            temp_file = f"temp_{uuid.uuid4()}.{ext}"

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

    except Exception as e:
        logger.error(f"Error processing lecture: {str(e)}")
        return JSONResponse({"error": str(e)}, status_code=500)

    finally:
        # Cleanup temporary files
        if temp_file and os.path.exists(temp_file):
            try:
                os.remove(temp_file)
            except:
                pass
        if temp_audio_path and os.path.exists(temp_audio_path):
            try:
                os.remove(temp_audio_path)
            except:
                pass

    return result

@app.get("/sessions")
def get_sessions(limit: int = 50):
    """Get list of all processing sessions"""
    try:
        sessions = database.list_sessions(limit)
        return {"sessions": sessions, "count": len(sessions)}
    except Exception as e:
        logger.error(f"Error fetching sessions: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/session/{session_id}")
def get_session(session_id: str):
    """Get specific session details"""
    try:
        result = database.get_result(session_id)
        if not result:
            raise HTTPException(status_code=404, detail="Session not found")
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching session: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/session/{session_id}")
def delete_session(session_id: str):
    """Delete a specific session"""
    try:
        deleted = database.delete_result(session_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Session not found")
        return {"message": "Session deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting session: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# ---------------------
# Run server
# ---------------------
if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)