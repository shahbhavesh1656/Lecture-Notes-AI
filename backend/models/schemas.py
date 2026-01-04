"""
Pydantic Models for Request/Response Validation
"""

from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime


class Flashcard(BaseModel):
    """Flashcard model"""
    term: str
    definition: str
    type: str


class MCQQuestion(BaseModel):
    """Multiple Choice Question model"""
    question: str
    options: List[str]
    correct_answer: int
    correct_text: str
    explanation: str


class ShortAnswerQuestion(BaseModel):
    """Short answer question model"""
    question: str
    sample_answer: str
    keywords_expected: List[str]


class Quiz(BaseModel):
    """Complete quiz model"""
    mcq: List[MCQQuestion]
    short_answer: List[ShortAnswerQuestion]


class DifficultyAnalysis(BaseModel):
    """Difficulty analysis model"""
    level: str
    color: str
    avg_sentence_length: float
    technical_density: float
    total_words: int
    unique_words: int
    technical_terms: List[str]


class ProcessingResult(BaseModel):
    """Complete processing result"""
    session_id: str
    filename: str
    transcript: str
    raw_transcript: str
    summary: str
    keywords: List[str]
    structured_notes: str
    flashcards: List[Flashcard]
    quiz: Quiz
    difficulty: DifficultyAnalysis
    timestamp: str


class SessionSummary(BaseModel):
    """Session summary for listing"""
    session_id: str
    filename: str
    timestamp: str
    created_at: str