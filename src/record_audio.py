#record_audio.py
import sounddevice as sd
import wavio
import threading
import numpy as np


def record_audio(filename="lecture.wav", fs=16000):
    print("🎙️ Recording... Press ENTER to stop.\n")
    recording = []
    stop_flag = threading.Event()

    def callback(indata, frames, time, status):
        if status:
            print(status)
        recording.append(indata.copy())

    # Start recording in a background thread
    stream = sd.InputStream(samplerate=fs, channels=1, callback=callback)
    stream.start()

    # Wait for the user to press ENTER
    input()
    stop_flag.set()

    stream.stop()
    stream.close()

    # Combine all chunks and save
    audio_data = np.concatenate(recording, axis=0)
    wavio.write(filename, audio_data, fs, sampwidth=2)
    print(f"✅ Saved recording as {filename}")


if __name__ == "__main__":
    record_audio()
