"""
YouTube Processing Service - FIXED
Handles YouTube video download and audio extraction
"""

import os
import logging
from pytube import YouTube

logger = logging.getLogger(__name__)

class YouTubeProcessor:
    def __init__(self, download_path="temp_audio"):
        self.download_path = download_path
        logger.info("YouTube Processor initialized")

    def clean_youtube_url(self, url: str) -> str:
        """Remove unnecessary query params from YouTube URL"""
        if "youtu.be" in url:
            return url.split("?")[0]
        elif "youtube.com/watch" in url:
            return url.split("&")[0]
        return url

    def download_audio(self, url: str) -> str:
        """
        Download audio from YouTube URL
        Returns path to downloaded audio file
        """
        url = self.clean_youtube_url(url)
        logger.info(f"Downloading audio from: {url}")
        
        try:
            # Create YouTube object
            yt = YouTube(url)
            
            # Get audio stream
            audio_stream = yt.streams.filter(only_audio=True).first()
            
            if not audio_stream:
                raise ValueError("No audio stream available for this video")
            
            # Download audio
            logger.info(f"Video title: {yt.title}")
            logger.info(f"Downloading audio stream...")
            
            output_file = audio_stream.download(filename="temp_youtube_audio")
            
            # Rename to .mp3 for better compatibility
            audio_path = self.download_path + ".mp3"
            if os.path.exists(audio_path):
                os.remove(audio_path)
            
            os.rename(output_file, audio_path)
            
            logger.info(f"Audio downloaded successfully: {audio_path}")
            return audio_path
            
        except Exception as e:
            logger.error(f"Error downloading audio: {e}")
            raise RuntimeError(f"YouTube download failed: {str(e)}")

    def transcribe_from_url(self, url: str) -> str:
        """
        Download YouTube audio and return file path for transcription
        """
        try:
            audio_file = self.download_audio(url)
            logger.info(f"Audio file ready for transcription: {audio_file}")
            return audio_file
        except Exception as e:
            logger.error(f"YouTube processing error: {e}")
            raise RuntimeError(f"YouTube video could not be processed: {str(e)}")