# src/lecture_pipeline.py
from record_audio import record_audio
from audio_cleaner import clean_audio
from transcribe_audio import transcribe_audio
from summarizer import summarize_text
from save_results import save_to_file

def main(): 
    print("🎧 Welcome to Lecture Digest!")
    record_audio("lecture.wav")
    
    # Step 3: Transcribe with Whisper
    text = transcribe_audio("lecture.wav")
    
    summary = summarize_text(text)
    
    # Step 5: Save results
    save_to_file(text, summary)
    
    print("\n✅ Lecture processing complete!")

if __name__ == "__main__":
    main()
