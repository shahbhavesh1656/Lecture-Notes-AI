"""
Video Processing Service
Extracts audio from video and transcribes
"""

import logging
from moviepy.editor import VideoFileClip
from services.audio_processor import AudioProcessor

logger = logging.getLogger(__name__)

class VideoProcessor:
    """Handles video transcription"""

    def __init__(self, model_size: str = "base"):
        logger.info("Video Processor initialized")
        self.audio_processor = AudioProcessor(model_size=model_size)

    def extract_audio(self, video_path: str, audio_path: str) -> str:
        """
        Extract audio from video file
        Args:
            video_path: Path to video
            audio_path: Path to save audio
        Returns:
            Path to extracted audio
        """
        logger.info(f"Extracting audio from video: {video_path}")
        try:
            clip = VideoFileClip(video_path)
            clip.audio.write_audiofile(audio_path, logger=None)
            clip.close()
            logger.info(f"Audio extracted to {audio_path}")
            return audio_path
        except Exception as e:
            logger.error(f"Error extracting audio from video: {str(e)}")
            raise

    def transcribe_video(self, video_path: str) -> str:
        """
        Transcribe video file
        """
        audio_path = video_path.rsplit(".", 1)[0] + "_audio.wav"
        self.extract_audio(video_path, audio_path)
        return self.audio_processor.transcribe_audio(audio_path)
