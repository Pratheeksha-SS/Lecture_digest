# save_results.py
from datetime import datetime
import os
import shutil
from database import SessionLocal, Lecture
import json


def save_to_file(transcript, summary, lecture_name=None, audio_path=None,
                 questions=None, examples=None, folder="outputs"):

    if not os.path.exists(folder):
        os.makedirs(folder)

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    if lecture_name and lecture_name.strip():
        clean_name = "".join(c for c in lecture_name if c.isalnum() or c in (" ", "_", "-")).strip()
        title = clean_name
        filename = f"{clean_name}_{timestamp}.txt"
    else:
        title = f"Lecture {timestamp}"
        filename = f"lecture_digest_{timestamp}.txt"

    filepath = os.path.join(folder, filename)

    # ---------- Save text file ----------
    with open(filepath, "w", encoding="utf-8") as f:
        f.write("🎧 LECTURE DIGEST\n")
        f.write("====================\n\n")
        f.write(f"📘 TITLE: {title}\n\n")
        f.write("📝 TRANSCRIPT:\n")
        f.write(transcript + "\n\n")
        f.write("✍️ SUMMARY:\n")
        f.write(str(summary) + "\n\n")
        f.write("❓ QUESTIONS:\n")
        f.write(json.dumps(questions, indent=4) if questions else "No questions detected")
        f.write("\n\n💡 EXAMPLES:\n")
        f.write(json.dumps(examples, indent=4) if examples else "No examples detected")

    # ---------- Copy audio ----------
    saved_audio_path = None
    if audio_path and os.path.exists(audio_path):
        audio_folder = os.path.join(folder, "audio_files")
        os.makedirs(audio_folder, exist_ok=True)
        audio_filename = f"{title}_{timestamp}.wav"
        saved_audio_path = os.path.join(audio_folder, audio_filename)
        shutil.copy(audio_path, saved_audio_path)

    # ---------- Save to database ----------
    try:
        db = SessionLocal()
        new_lecture = Lecture(
            title=title,
            transcript=transcript,
            summary=summary,
            questions=json.dumps(questions),   # SAVE QUESTIONS ❤️
            examples=json.dumps(examples),     # SAVE EXAMPLES ❤️
            file_path=saved_audio_path if saved_audio_path else filepath
        )
        db.add(new_lecture)
        db.commit()
        db.close()

    except Exception as e:
        print("⚠️ DB Save Error:", e)

    return filepath, saved_audio_path
