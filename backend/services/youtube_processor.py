from pytube import YouTube
import os
import logging

logger = logging.getLogger(__name__)

class YouTubeProcessor:
    def __init__(self, download_path="temp_audio.wav"):
        self.download_path = download_path

    def clean_youtube_url(self, url: str) -> str:
        """Remove unnecessary query params from YouTube URL"""
        if "youtu.be" in url:
            return url.split("?")[0]
        elif "youtube.com/watch" in url:
            return url.split("&")[0]
        return url

    def download_audio(self, url: str) -> str:
        """Download audio from YouTube URL"""
        url = self.clean_youtube_url(url)
        try:
            yt = YouTube(url)
            stream = yt.streams.filter(only_audio=True).first()
            if not stream:
                raise ValueError("No audio stream available for this video")
            temp_file = "temp.mp4"
            stream.download(filename=temp_file)
            # Convert to WAV if needed
            os.rename(temp_file, self.download_path)
            return self.download_path
        except Exception as e:
            logger.error(f"Error downloading audio: {e}")
            raise

    def transcribe_from_url(self, url: str):
        """Download and return audio file path for transcription"""
        try:
            audio_file = self.download_audio(url)
            return audio_file
        except Exception as e:
            raise RuntimeError(f"YouTube video could not be processed: {str(e)}")
