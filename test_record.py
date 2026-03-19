import streamlit as st
from audio_recorder_streamlit import audio_recorder

st.title("🎤 Test Audio Recorder")

audio_bytes = audio_recorder()

if audio_bytes:
    st.audio(audio_bytes, format="audio/wav")
    st.success("✅ Recording captured successfully!")
