#audio_cleaner.py
import noisereduce as nr
import soundfile as sf
import librosa
import numpy as np
import os


def clean_audio(input_path, output_path=None):
    """
    Cleans audio by:
      1. Trimming silence
      2. Reducing background noise
      3. Normalizing loudness for consistent input to Whisper
    """

    if output_path is None:
        base, ext = os.path.splitext(input_path)
        output_path = f"{base}_clean{ext}"

    # Load audio file
    y, sr = librosa.load(input_path, sr=None)

    # Step 1: Trim leading and trailing silence
    y, _ = librosa.effects.trim(y, top_db=25)

    # Step 2: Reduce noise (using first 0.5 sec as noise profile if possible)
    noise_sample = y[:int(0.5 * sr)] if len(y) > sr // 2 else y
    reduced_noise = nr.reduce_noise(y=y, y_noise=noise_sample, sr=sr, prop_decrease=0.9)

    # Step 3: Normalize audio to -1 to 1 range (prevents distortion)
    reduced_noise = reduced_noise / np.max(np.abs(reduced_noise) + 1e-6)

    # Step 4: Save cleaned audio
    sf.write(output_path, reduced_noise, sr)
    return output_path


# --- Optional test ---
if __name__ == "__main__":
    path = "sample.wav"
    if os.path.exists(path):
        out = clean_audio(path)
        print(f"✅ Cleaned audio saved to: {out}")
    else:
        print("⚠️ Test file not found. Please place 'sample.wav' in the current folder.")
