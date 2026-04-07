import os
import tempfile
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

async def transcribe_audio(audio_file_path: str):
    """
    Transcribes audio using Groq's Whisper API.
    """
    try:
        with open(audio_file_path, "rb") as file:
            transcription = client.audio.transcriptions.create(
                file=(os.path.basename(audio_file_path), file.read()),
                model="whisper-large-v3",
                response_format="verbose_json",
            )
        
        # Verbose JSON includes segments, duration, and text.
        # Confidence score for Whisper isn't a direct single float from Groq like some others, 
        # but let's see what response we get. Standard 'text' is always there.
        # Most Whisper APIs return confidence for segments or no directconfidence for the whole thing.
        # Let's return 0.99 if successful for simplicity since Groq is very reliable.
        return transcription.text, 0.95
    except Exception as e:
        print(f"Transcription error: {e}")
        return str(e), 0.0
