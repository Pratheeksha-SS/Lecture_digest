# ui_streamlit.py
import streamlit as st
import tempfile
import os
import json
from transcribe_audio import transcribe_audio
from summarizer import summarize_text
from save_results import save_to_file
from audio_cleaner import clean_audio
from database import SessionLocal, Lecture, HAS_SQLALCHEMY
from pdf_generator import create_pdf
from email_sender import send_email
# Use student_emails module (consolidated)
from student_emails import save_email, get_all_emails, clear_email_list, remove_email

# ---------- PAGE SETTINGS ----------
st.set_page_config(page_title="Lecture Digest", page_icon="🎧", layout="wide")
st.markdown(
    "<h1 style='text-align:center; font-size:50px; color:#04FF4F;'>🎧 AI-Powered Lecture Analysis and Learning Content Generation System</h1>",
    unsafe_allow_html=True
)
st.markdown(
    "<h3 class='floating-subtitle' style='text-align:center; color:#04FF4F; border-bottom: 2px solid white; padding-bottom: 10px; font-size:28px;'>Record, Transcribe, Summarize & Save your lectures instantly 🧠</h3>",
    unsafe_allow_html=True
)
st.write("---")


# ---------- STYLE ----------
st.markdown("""
<style>
.stApp {
    background-color: black !important;
}
body, .stApp {
    color: #000000 !important;
    font-family: "Poppins", sans-serif;
    font-size: 24px !important;
}
.floating-subtitle {
    animation: float 3s ease-in-out infinite;
}
@keyframes float {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-10px); }
}
div.stButton > button {
    background: linear-gradient(90deg, #7e22ce 0%, #c026d3 100%) !important;
    color: white !important;
    font-weight: 600 !important;
    font-size: 20px !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 0.6em 1.8em !important;
    box-shadow: 0px 0px 15px rgba(192, 38, 211, 0.5) !important;
    transition: all 0.3s ease-in-out !important;
}
div.stButton > button:hover {
    transform: scale(1.07);
    background: linear-gradient(90deg, #8b5cf6 0%, #ec4899 100%) !important;
    box-shadow: 0px 0px 20px rgba(192, 38, 211, 0.8) !important;
}
/* Tab labels styling */
/* 💜💖 Always purple → pink gradient for both Record/Upload tabs */
button[role="tab"] {
    background: linear-gradient(90deg, #7e22ce 0%, #c026d3 100%) !important; /* gradient */
    color: white !important;                 /* white text */
    border: 3px solid #c026d3 !important;    /* pink border */
    border-radius: 18px !important;          /* rounded corners */
    font-size: 26px !important;              /* large text */
    font-weight: 800 !important;             /* bold */
    padding: 20px 40px !important;           /* space inside box */
    margin: 10px !important;                 /* space between boxes */
    text-transform: uppercase !important;
    transition: all 0.3s ease-in-out !important;
    box-shadow: 0 0 25px rgba(192, 38, 211, 0.6) !important; /* soft glow */
}

/* 🖱️ Hover effect — brighter gradient and slight scale */
button[role="tab"]:hover {
    transform: scale(1.07);
    background: linear-gradient(90deg, #8b5cf6 0%, #ec4899 100%) !important;
    box-shadow: 0 0 35px rgba(236, 72, 153, 0.8) !important;
}

/* ✅ Active tab (same color — no change) */
button[role="tab"][aria-selected="true"] {
    background: linear-gradient(90deg, #7e22ce 0%, #c026d3 100%) !important;
    color: white !important;
    transform: scale(1.07);
    border: 3px solid #c026d3 !important;
    box-shadow: 0 0 35px rgba(236, 72, 153, 0.8) !important;
}

            
/* Override text color for all elements */
* {
    color: #ffffff !important;
}

/* 🎤 Mic inside audio recorder white circle should be black */
[data-testid="stAudioInput"] svg {
    fill: black !important;
    color: black !important;
}

/* 📁 File uploader area (drag box) should be black inside white border */
[data-testid="stFileUploaderDropzone"] {
    background-color: #000000 !important;
    border: 2px dashed #04FF4F !important;
}
[data-testid="stFileUploaderDropzone"] * {
    color: white !important;
}

/* 🎧 Custom mic icon styling (purple to pink gradient + centered + blink effect) */
.mic-container {
    display: flex;
    justify-content: center;
    align-items: center;
    margin-top: 10px;
}
/* 🎧 Mic icon with purple to dark blue gradient */
.mic-gradient {
    width: 80px;
    height: 80px;
    background: linear-gradient(135deg, #7e22ce, #00008B);
    -webkit-mask-image: url('src/assets/mic_icon.png');
    -webkit-mask-repeat: no-repeat;
    -webkit-mask-position: center;
    -webkit-mask-size: contain;
    mask-image: url('src/assets/mic_icon.png');
    mask-repeat: no-repeat;
    mask-position: center;
    mask-size: contain;
    animation: pulse 1.5s infinite ease-in-out;
}
@keyframes pulse {
    0% { transform: scale(1); opacity: 1; }
    50% { transform: scale(1.15); opacity: 0.6; }
    100% { transform: scale(1); opacity: 1; }
}

/* 📄 Download as PDF button (purple → dark pink gradient) */
.download-button > button, div.stDownloadButton > button {
    background: linear-gradient(90deg, #7e22ce 0%, #c026d3 100%) !important;
    color: white !important;
    font-weight: 600 !important;
    font-size: 20px !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 0.6em 1.8em !important;
    box-shadow: 0px 0px 15px rgba(192, 38, 211, 0.5) !important;
    transition: all 0.3s ease-in-out !important;
}
.download-button > button:hover, div.stDownloadButton > button:hover {
    transform: scale(1.07);
    background: linear-gradient(90deg, #8b5cf6 0%, #ec4899 100%) !important;
    box-shadow: 0px 0px 20px rgba(236, 72, 153, 0.8) !important;
}

/* 📁 Browse Files button (purple → dark pink gradient fix for all Streamlit versions) */
[data-testid="stFileUploader"] div button,
[data-testid="stFileUploader"] section button,
button[kind="secondaryFormSubmit"] {
    background: linear-gradient(90deg, #7e22ce 0%, #c026d3 100%) !important;
    color: white !important;
    font-weight: 600 !important;
    font-size: 16px !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 0.5em 1.5em !important;
    box-shadow: 0px 0px 12px rgba(192, 38, 211, 0.5) !important;
    transition: all 0.3s ease-in-out !important;
}
[data-testid="stFileUploader"] div button:hover,
[data-testid="stFileUploader"] section button:hover,
button[kind="secondaryFormSubmit"]:hover {
    transform: scale(1.05);
    background: linear-gradient(90deg, #8b5cf6 0%, #ec4899 100%) !important;
    box-shadow: 0px 0px 20px rgba(236, 72, 153, 0.8) !important;
}

/* Ensure text input text is black */
.stTextInput input {
    color: black !important;
}

/* Q/A card styles */
.qcard, .ecard {
  background: linear-gradient(180deg, rgba(30,20,60,0.95), rgba(10,5,30,0.95));
  border-radius: 10px;
  padding: 10px 12px;
  margin: 8px 0;
  box-shadow: 0 0 18px rgba(124,58,237,0.25);
  color: #ffffff !important;
  font-weight: 600;
}
.qcard { border-left: 6px solid #7e22ce; }   /* purple accent for questions */
.ecard { border-left: 6px solid #ec4899; }   /* pink accent for examples */
.qcard small, .ecard small { color: #e6e6e6 !important; font-weight: 500; display:block; margin-top:6px; }

</style>
""", unsafe_allow_html=True)


# ---------- AUDIO INPUT ----------
st.markdown("<h1 style='color:#04FF4F; font-size:32px; text-align:center; margin-top:20px;'>🎙️ Record or 📤 Upload your lecture audio</h1>", unsafe_allow_html=True)
tab1, tab2 = st.tabs(["🎤 Record Audio", "📁 Upload File"])


# ---------- TAB 1: RECORD ----------
with tab1:
    col1, col2 = st.columns([1, 3])
    with col1:
        st.markdown('<div class="mic-container"><div class="mic-gradient"></div></div>', unsafe_allow_html=True)
    with col2:
        pass

    audio_data = st.audio_input("Record your lecture audio")

    if audio_data is not None:
        st.audio(audio_data)
        st.success("✅ Audio recorded successfully!")

        # Lecture name input
        lecture_name = st.text_input("📘 Enter Lecture Name", placeholder="e.g. AI Unit 3 Lecture")

        if st.button("🚀 Start Processing Recorded Audio"):
            with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
                tmp.write(audio_data.getbuffer())
                temp_path = tmp.name

            with st.spinner("🧠 Processing your audio..."):
                st.markdown("<style>.stSpinner > div > div { color: white !important; }</style>", unsafe_allow_html=True)

                cleaned_path = clean_audio(temp_path)
                text = transcribe_audio(cleaned_path)
                summary = summarize_text(text)

                # ---- NEW: Detect Questions & Examples ----
                try:
                    from classify_segments import classify_text, extract_questions, extract_examples
                    classified = classify_text(text)
                    questions = extract_questions(classified)
                    examples = extract_examples(classified)
                except Exception:
                    questions = []
                    examples = []

                # ---- SAVE RESULTS (CORRECTED) ----
                path, saved_audio = save_to_file(
                    transcript=text,
                    summary=summary,
                    lecture_name=lecture_name,
                    audio_path=cleaned_path,
                    questions=questions,
                    examples=examples
                )

                # ---- Save metadata JSON file ----
                try:
                    meta_path = os.path.splitext(path)[0] + "_meta.json"
                    meta_data = {
                        "questions": [q["sentence"] for q in questions],
                        "examples": [e["sentence"] for e in examples]
                    }
                    with open(meta_path, "w", encoding="utf-8") as mf:
                        json.dump(meta_data, mf, ensure_ascii=False, indent=2)
                except Exception:
                    pass

            st.success(f"✅ Results saved to: {path}")

            # ---------- OUTPUT UI ----------
            c1, c2 = st.columns(2)

            with c1:
                st.header("📝 Transcript")
                st.write(text)

            with c2:
                st.header("📄 Summary")
                st.write(summary)

                if questions:
                    st.subheader("❓ Detected Questions")
                    for q in questions:
                        st.markdown(f"<div class='qcard'>{q['sentence']}</div>", unsafe_allow_html=True)

                if examples:
                    st.subheader("💡 Detected Examples")
                    for ex in examples:
                        st.markdown(f"<div class='ecard'>{ex['sentence']}</div>", unsafe_allow_html=True)

            # ---------- PDF DOWNLOAD ----------
            pdf_path = create_pdf(text, summary, questions=[q["sentence"] for q in questions], examples=[ex["sentence"] for ex in examples])
            with open(pdf_path, "rb") as f:
                st.download_button(
                    label="📄 Download as PDF",
                    data=f,
                    file_name=os.path.basename(pdf_path),
                    mime="application/pdf",
                    key="record_pdf_button",
                    help="Download transcript & summary as PDF",
                )

            st.markdown('<style>.stDownloadButton{display:flex;justify-content:center;margin-top:10px;}</style>', unsafe_allow_html=True)


# ---------- TAB 2: UPLOAD FILE ----------
with tab2:
    uploaded = st.file_uploader("Upload your audio file (.wav, .mp3, .m4a)", type=["wav", "mp3", "m4a"])
    if uploaded:
        st.audio(uploaded, format="audio/wav")

        # ✅ Added lecture name input here
        lecture_name = st.text_input("📘 Enter Lecture Name", placeholder="e.g. AI Unit 3 Lecture")

        if st.button("🚀 Start Processing Uploaded File"):
            with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
                tmp.write(uploaded.read())
                temp_path = tmp.name

            with st.spinner("🧠 Processing your file..."):
                cleaned_path = clean_audio(temp_path)
                text = transcribe_audio(cleaned_path)
                summary = summarize_text(text)

                # ---- NEW: Detect Questions & Examples for processed audio ----
                try:
                    from classify_segments import classify_text, extract_questions, extract_examples
                    classified = classify_text(text)
                    questions = extract_questions(classified)
                    examples = extract_examples(classified)
                except Exception:
                    questions = []
                    examples = []

                # ---- SAVE RESULTS (CORRECTED) ----
                path, saved_audio = save_to_file(
                    transcript=text,
                    summary=summary,
                    lecture_name=lecture_name,
                    audio_path=cleaned_path,
                    questions=questions,
                    examples=examples
                )

                # ---- Save metadata (optional) ----
                try:
                    meta_path = os.path.splitext(path)[0] + "_meta.json"
                    meta_data = {
                        "questions": [q["sentence"] for q in questions],
                        "examples": [e["sentence"] for e in examples]
                    }
                    with open(meta_path, "w", encoding="utf-8") as mf:
                        json.dump(meta_data, mf, ensure_ascii=False, indent=2)
                except Exception:
                    pass

            st.success(f"✅ Results saved to: {path}")
            c1, c2 = st.columns(2)

            with c1:
                st.header("📝 Transcript")
                st.write(text)

            with c2:
                st.header("📄 Summary")
                st.write(summary)

                # ---- SHOW QUESTIONS ----
                if questions:
                    st.subheader("❓ Detected Questions")
                    for q in questions:
                        st.markdown(f"<div class='qcard'>{q['sentence']}</div>", unsafe_allow_html=True)

                # ---- SHOW EXAMPLES ----
                if examples:
                    st.subheader("💡 Detected Examples")
                    for ex in examples:
                        st.markdown(f"<div class='ecard'>{ex['sentence']}</div>", unsafe_allow_html=True)

            # ---- PDF DOWNLOAD ----
            pdf_path = create_pdf(text, summary, questions=[q["sentence"] for q in questions], examples=[ex["sentence"] for ex in examples])
            with open(pdf_path, "rb") as f:
                st.download_button(
                    label="📄 Download as PDF",
                    data=f,
                    file_name=os.path.basename(pdf_path),
                    mime="application/pdf",
                    key="upload_pdf_button",
                )
            st.markdown('<style>.stDownloadButton{display:flex;justify-content:center;margin-top:10px;}</style>', unsafe_allow_html=True)

# ---------- MANAGE STUDENT EMAIL LIST ----------
st.write("---")
st.markdown("<h3 style='color:#04FF4F;'>👥 Manage Student Email List</h3>", unsafe_allow_html=True)

# --- Add email input ---
new_email = st.text_input("Enter student email to add:", placeholder="e.g. student1@gmail.com")

col1, col2 = st.columns([1, 1])
with col1:
    if st.button("➕ Add Email"):
        if new_email:
            try:
                save_email(new_email)
                st.success(f"✅ Added {new_email}")
            except Exception as e:
                st.error(f"Could not save email: {e}")
        else:
            st.warning("⚠️ Please enter an email before adding.")
with col2:
    if st.button("🗑️ Clear All Emails"):
        try:
            clear_email_list()
            st.warning("🧹 All saved student emails removed.")
        except Exception as e:
            st.error(f"Could not clear emails: {e}")

# --- View or hide email list (toggle) ---
if "show_emails" not in st.session_state:
    st.session_state.show_emails = False

if st.button("📋 View Current Student Emails"):
    st.session_state.show_emails = not st.session_state.show_emails

if st.session_state.show_emails:
    emails = get_all_emails()
    if emails:
        st.markdown(
            """
            <div style='background-color:white; 
                        border:2px solid #04FF4F; 
                        border-radius:10px; 
                        padding:12px; 
                        color:black;'>
            """, unsafe_allow_html=True)
        for e in emails:
            colA, colB = st.columns([4, 1])
            with colA:
                st.write(f"📨 {e}")
            with colB:
                if st.button(f"❌ Delete", key=f"del_email_{e}"):
                    remove_email(e)
                    st.warning(f"Deleted {e}")
                    st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
    else:
        st.info("No student emails saved yet.")


## ---------- VIEW SAVED LECTURES ----------
st.write("---")
st.markdown("<h3 style='color:#04FF4F;'>📚 Lecture History</h3>", unsafe_allow_html=True)

# 🔥 Gradient styles
st.markdown("""
<style>
.qcard, .ecard {
    padding: 12px 18px;
    margin: 8px 0;
    border-radius: 12px;
    background: linear-gradient(135deg, #b300ff, #ff007f);
    color: white !important;
    font-size: 16px;
    font-weight: 600;
    box-shadow: 0 0 12px rgba(255, 0, 128, 0.6);
    animation: fadeIn 0.4s ease-out;
}
@keyframes fadeIn {
    from { opacity: 0; transform: translateY(5px); }
    to   { opacity: 1; transform: translateY(0); }
}
</style>
""", unsafe_allow_html=True)

# Toggle flags
if "show_lectures" not in st.session_state:
    st.session_state.show_lectures = False
if "show_qe" not in st.session_state:
    st.session_state.show_qe = True

col1, col2 = st.columns([3, 1])
with col1:
    if st.button("📚 View Saved Lectures"):
        st.session_state.show_lectures = not st.session_state.show_lectures
with col2:
    st.session_state.show_qe = st.checkbox("Show Detected Qs & Examples", value=st.session_state.show_qe)

# Start view
if st.session_state.show_lectures:
    db = SessionLocal()
    try:
        lectures = db.query(Lecture).order_by(Lecture.created_at.desc()).all()

        if not lectures:
            st.info("No lectures saved yet.")
        else:

            # ---- Search & Filter ----
            st.markdown("### 🔍 Search or Filter Lectures")

            st.markdown("""
<style>
input[type="text"], div[data-baseweb="select"] > div {
    background-color: white !important;
    color: black !important;
    border: 2px solid #04FF4F !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    padding: 0.5em 0.8em !important;
    box-shadow: 0px 0px 10px rgba(4,255,79,0.3) !important;
}
div[data-baseweb="select"] > div * {
    color: black !important;
}
div[data-baseweb="select"] * {
    color: black !important;
}
[data-baseweb="select"] span {
    color: black !important;
}
[data-baseweb="select"] div {
    color: black !important;
}
[data-baseweb="select"] [data-baseweb="menu"] * {
    color: black !important;
}
[data-baseweb="select"] [role="option"] {
    color: black !important;
}
[data-baseweb="select"] [data-baseweb="select"] {
    color: black !important;
}
div[data-baseweb="select"] > div > div {
    color: black !important;
}
[data-baseweb="select"] [data-baseweb="menu"] [role="option"] {
    color: black !important;
}
</style>
""", unsafe_allow_html=True)

            search_query = st.text_input("Enter keyword or title to search:")
            sort_option = st.selectbox("Sort by:", ("Newest First", "Oldest First", "Title (A–Z)", "Title (Z–A)"))

            if sort_option == "Oldest First":
                lectures = sorted(lectures, key=lambda x: x.created_at)
            elif sort_option == "Title (A–Z)":
                lectures = sorted(lectures, key=lambda x: x.title.lower())
            elif sort_option == "Title (Z–A)":
                lectures = sorted(lectures, key=lambda x: x.title.lower(), reverse=True)

            # ---- META Loader ----
            def get_meta(lec):
                try:
                    if lec.file_path:
                        meta_path = os.path.splitext(lec.file_path)[0] + "_meta.json"
                        if os.path.exists(meta_path):
                            with open(meta_path, "r", encoding="utf-8") as mf:
                                meta = json.load(mf)
                                return meta.get("questions", []), meta.get("examples", [])
                except:
                    pass
                return [], []

            # ---- Apply search filter ----
            if search_query:
                ql = search_query.lower()
                lectures = [
                    lec for lec in lectures
                    if ql in lec.title.lower()
                    or ql in lec.transcript.lower()
                    or ql in lec.summary.lower()
                    or any(ql in q.lower() for q in get_meta(lec)[0])
                    or any(ql in e.lower() for e in get_meta(lec)[1])
                ]

            if not lectures:
                st.warning("No lectures match your search.")
            else:

                # -----------------------------
                # ⭐ FILTERING FUNCTIONS
                # -----------------------------
                def filter_questions(q_list):
                    filtered = []
                    for q in q_list:
                        text = q["sentence"].strip()
                        if (
                            len(text.split()) <= 15
                            and not text.lower().startswith(("example", "for example"))
                        ):
                            filtered.append(q)
                    return filtered[:5]

                def filter_examples(ex_list):
                    filtered = []
                    for ex in ex_list:
                        text = ex["sentence"].strip()
                        if (
                            len(text.split()) <= 20
                        ):
                            filtered.append(ex)
                    return filtered[:5]

                # -----------------------------

                for lec in lectures:
                    with st.expander(f"📄 {lec.title} — {lec.created_at.strftime('%Y-%m-%d %H:%M:%S')}"):

                        # ---- Load questions/examples ----
                        questions = []
                        examples = []
                        try:
                            if lec.file_path:
                                meta_path = os.path.splitext(lec.file_path)[0] + "_meta.json"
                                if os.path.exists(meta_path):
                                    with open(meta_path, "r", encoding="utf-8") as mf:
                                        meta = json.load(mf)
                                        questions = [{"sentence": q} for q in meta.get("questions", [])]
                                        examples = [{"sentence": e} for e in meta.get("examples", [])]
                        except:
                            pass

                        # ---- If still empty → classify on the fly ----
                        if not questions and not examples:
                            try:
                                from classify_segments import classify_text, extract_questions, extract_examples
                                res = classify_text(lec.transcript)
                                questions = extract_questions(res)
                                examples = extract_examples(res)
                            except:
                                pass

                        # ⭐ Apply filtering
                        questions = filter_questions(questions)
                        examples = filter_examples(examples)

                        # ---- Transcript ----
                        st.write("📝 **Transcript:**")
                        st.write(lec.transcript)

                        # ---- Summary ----
                        st.write("✍️ **Summary:**")
                        st.write(lec.summary)

                        # ---- Display filtered Q/E ----
                        if st.session_state.show_qe:
                            if questions:
                                st.markdown("### ❓ Detected Questions")
                                for q in questions:
                                    st.markdown(f"<div class='qcard'>{q['sentence']}</div>", unsafe_allow_html=True)

                            if examples:
                                st.markdown("### 💡 Detected Examples")
                                for ex in examples:
                                    st.markdown(f"<div class='ecard'>{ex['sentence']}</div>", unsafe_allow_html=True)

                        # ---- Audio ----
                        if lec.file_path and lec.file_path.endswith(".wav") and os.path.exists(lec.file_path):
                            st.audio(lec.file_path, format="audio/wav")

                        # ---- PDF ----
                        pdf_path = create_pdf(lec.transcript, lec.summary, questions=[q["sentence"] for q in questions], examples=[ex["sentence"] for ex in examples])
                        with open(pdf_path, "rb") as f:
                            st.download_button(
                                label="📄 Download as PDF",
                                data=f,
                                file_name=os.path.basename(pdf_path),
                                mime="application/pdf",
                                key=f"download_{lec.id}",
                            )

                        # ---- Email ----
                        st.markdown("### ✉️ Email this Lecture Digest")
                        receiver_email = st.text_input("Enter recipient email:",
                                                       placeholder="e.g. example@gmail.com",
                                                       key=f"email_{lec.id}")

                        if st.button("📤 Send to All Students", key=f"send_all_{lec.id}"):
                            try:
                                students = get_all_emails()
                                for stu in students:
                                    send_email(
                                        stu,
                                        subject=f"Lecture Digest — {lec.title}",
                                        body="Hello, please find your Lecture Digest attached.",
                                        attachment_path=pdf_path
                                    )
                                st.success("✅ Sent to all students!")
                            except Exception as e:
                                st.error(f"Error: {e}")

                        # ---- Delete ----
                        if st.button(f"🗑️ Delete {lec.title}", key=f"del_{lec.id}"):
                            try:
                                if lec.file_path and os.path.exists(lec.file_path):
                                    os.remove(lec.file_path)

                                try:
                                    meta_path = os.path.splitext(lec.file_path)[0] + "_meta.json"
                                    if os.path.exists(meta_path):
                                        os.remove(meta_path)
                                except:
                                    pass

                                db.query(Lecture).filter(Lecture.id == lec.id).delete()
                                db.commit()
                                st.success(f"Deleted {lec.title}")

                            except Exception as e:
                                st.error(f"Error deleting: {e}")

    finally:
        db.close()
