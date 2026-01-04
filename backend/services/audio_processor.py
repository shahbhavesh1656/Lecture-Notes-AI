# PLACEHOLDER - Copy code from artifacts
"""
Audio Processing Service
Handles speech-to-text conversion using OpenAI Whisper
"""

import whisper
import torch
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class AudioProcessor:
    """
    Handles audio file processing and speech-to-text conversion
    """
    
    def __init__(self, model_size: str = "base"):
        """
        Initialize Whisper model
        
        Args:
            model_size: Size of Whisper model ('tiny', 'base', 'small', 'medium', 'large')
                       'base' is a good balance of speed and accuracy
        """
        logger.info(f"Loading Whisper model: {model_size}")
        
        # Check if CUDA is available for GPU acceleration
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        logger.info(f"Using device: {self.device}")
        
        # Load the Whisper model
        self.model = whisper.load_model(model_size, device=self.device)
        logger.info("Whisper model loaded successfully")
    
    def transcribe_audio(self, audio_path: str) -> str:
        """
        Convert audio file to text using Whisper
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            Transcribed text
        """
        try:
            logger.info(f"Transcribing audio file: {audio_path}")
            
            # Transcribe audio with Whisper
            result = self.model.transcribe(
                audio_path,
                language="en",  # Specify English (or None for auto-detect)
                task="transcribe",
                verbose=False
            )
            
            transcript = result["text"].strip()
            
            logger.info(f"Transcription complete. Length: {len(transcript)} chars")
            
            return transcript
            
        except Exception as e:
            logger.error(f"Error transcribing audio: {str(e)}")
            raise Exception(f"Failed to transcribe audio: {str(e)}")
    
    def transcribe_with_timestamps(self, audio_path: str) -> dict:
        """
        Transcribe audio with word-level timestamps
        Useful for creating interactive transcripts
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            Dictionary with transcript and timestamps
        """
        try:
            result = self.model.transcribe(
                audio_path,
                language="en",
                task="transcribe",
                verbose=False,
                word_timestamps=True
            )
            
            return {
                "text": result["text"],
                "segments": result["segments"]
            }
            
        except Exception as e:
            logger.error(f"Error transcribing with timestamps: {str(e)}")
            raise Exception(f"Failed to transcribe with timestamps: {str(e)}")