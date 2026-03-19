#trancribe_audio.py
import whisper
import os

def transcribe_audio(audio_file: str) -> str:
    """
    Transcribe audio to text using OpenAI Whisper (runs locally, supports CPU/GPU).
    Automatically picks up 'base' model for balanced speed and accuracy.
    """
    try:
        # Load Whisper model (you can change to "small" or "tiny" for faster but less accurate)
        model = whisper.load_model("base")  # options: tiny, base, small, medium, large

        print("🎧 Transcribing using Whisper... (this may take a few seconds)")
        result = model.transcribe(audio_file)

        text = result.get("text", "").strip()
        if not text:
            raise RuntimeError("No text detected in audio file.")

        print("✅ Transcription complete.")
        return text

    except Exception as e:
        raise RuntimeError(f"Whisper transcription failed: {e}")
