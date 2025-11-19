import os
from openai import OpenAI
import hashlib
import time

class TTSService:
    """Service for text-to-speech conversion"""

    def __init__(self):
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            print("WARNING: OPENAI_API_KEY not set. TTS will fail.")
        self.client = OpenAI(api_key=api_key) if api_key else None
        self.audio_cache_dir = os.path.join(os.path.dirname(__file__), '..', '..', 'static', 'audio')
        os.makedirs(self.audio_cache_dir, exist_ok=True)

    def generate_audio(self, text, voice='alloy'):
        """
        Generate audio from text using OpenAI TTS
        Returns URL to the audio file
        voice options: alloy, echo, fable, onyx, nova, shimmer
        """
        if not self.client:
            raise Exception("OpenAI API key not configured")

        # Create hash of text for caching
        text_hash = hashlib.md5(text.encode()).hexdigest()
        audio_filename = f"{text_hash}.mp3"
        audio_path = os.path.join(self.audio_cache_dir, audio_filename)

        # Check if already cached
        if os.path.exists(audio_path):
            return f"/static/audio/{audio_filename}"

        try:
            # Generate speech
            response = self.client.audio.speech.create(
                model="tts-1",  # or "tts-1-hd" for higher quality
                voice=voice,
                input=text
            )

            # Save to file
            response.stream_to_file(audio_path)

            return f"/static/audio/{audio_filename}"

        except Exception as e:
            print(f"Error generating TTS audio: {e}")
            raise

    def get_supported_voices(self):
        """Return list of supported voice options"""
        return ['alloy', 'echo', 'fable', 'onyx', 'nova', 'shimmer']
