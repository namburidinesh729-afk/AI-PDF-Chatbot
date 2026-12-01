"""Audio transcription using the Groq service already used by this app."""

import os

from groq import Groq


def transcribe_audio(audio_file) -> str:
    """Return a text transcript for a Streamlit audio upload."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY is not configured for voice dictation.")

    transcript = Groq(api_key=api_key).audio.transcriptions.create(
        file=(
            audio_file.name or "dictation.wav",
            audio_file.getvalue(),
            audio_file.type or "audio/wav",
        ),
        model="whisper-large-v3-turbo",
        response_format="json",
    )
    return transcript.text.strip()
