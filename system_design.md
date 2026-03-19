# System Design for Lecture Digest

## 1. High Level Design

### Overview
Lecture Digest is a web-based application designed to streamline the processing of lecture audio recordings. It enables users to record or upload audio files, transcribe them into text, generate summaries, extract key educational elements such as questions and examples, store the processed data, and share results through PDF reports or email notifications. The system is built with a modular architecture to ensure scalability, maintainability, and ease of use, primarily targeting educators and students for lecture management.

### Architecture
The system follows a client-server-like structure but operates locally:
- **Frontend**: A user-friendly web interface built with Streamlit for interaction.
- **Backend**: A collection of Python modules handling audio processing, natural language processing (NLP), data storage, and output generation. All processing is performed locally on the user's machine.
- **Storage**: A database layer supporting both SQL-based (SQLite) and file-based (JSON) storage for flexibility.
- **External Dependencies**: Relies on pre-trained AI models (e.g., Whisper, BART) and libraries; no external APIs or cloud services are required.

### Key Components
- **Audio Input Module**: Handles recording or uploading audio files.
- **Audio Processing Module**: Cleans and preprocesses audio for optimal transcription.
- **Transcription Module**: Converts audio to text using speech-to-text models.
- **Summarization Module**: Generates concise summaries from transcripts.
- **Classification Module**: Identifies and extracts questions and examples from the text.
- **Storage Module**: Manages persistence of lecture data and metadata.
- **Output Generation Module**: Creates PDF reports and handles email distribution.
- **User Interface Module**: Provides the interactive web app for users.
- **Evaluation Module**: Assesses the accuracy and performance of the system's outputs.

### Data Flow Diagram
```
[User Input: Audio (Record/Upload)]
          |
          v
[Audio Cleaning] --> [Transcription] --> [Summarization] --> [Classification]
          |                |                |                |
          v                v                v                v
[Cleaned Audio] --> [Transcript] --> [Summary] --> [Questions/Examples]
          |
          v
[Storage (DB + Files)] --> [Output Generation (PDF/Email)] --> [User Output]
```

1. **Audio Input**: User records audio via microphone or uploads a file (.wav, .mp3, .m4a).
2. **Audio Cleaning**: Raw audio is processed to remove noise and improve quality.
3. **Transcription**: Cleaned audio is converted to text using AI models.
4. **Summarization**: The transcript is summarized into key points.
5. **Classification**: Text is analyzed to extract questions and examples.
6. **Storage**: All results (transcript, summary, classifications, audio file) are saved to the database and file system.
7. **Output**: Users can download PDFs or send emails with the digest to students.

### Non-Functional Requirements
- **Performance**: Processing time should be reasonable (e.g., <5 minutes for a 1-hour lecture on standard hardware).
- **Accuracy**: High transcription and summarization quality using state-of-the-art models.
- **Usability**: Intuitive UI with real-time feedback.
- **Scalability**: Modular design allows for easy addition of features.
- **Security**: Local processing ensures data privacy; no data sent to external servers.

## 2. Detailed Design

### Audio Input Module
- **Files**: `record_audio.py`, `ui_streamlit.py` (tabs for recording/uploading).
- **Purpose**: Capture audio input from users.
- **Inputs**:
  - Microphone recording: Real-time audio stream.
  - File upload: Audio file path.
- **Outputs**: Temporary or permanent audio file path (.wav).
- **Algorithm/Logic**:
  - For recording: Use Streamlit's `st.audio_input` to capture and save to tempfile.
  - For upload: Accept files via `st.file_uploader`, validate types, save to tempfile.
- **Dependencies**: Streamlit, tempfile, os.
- **Error Handling**: Validate file formats; handle recording failures.

### Audio Processing Module
- **Files**: `audio_cleaner.py`.
- **Purpose**: Enhance audio quality for better transcription accuracy.
- **Inputs**: Raw audio file path.
- **Outputs**: Cleaned audio file path.
- **Algorithm/Logic**:
  - Load audio using libraries like pydub.
  - Apply noise reduction (e.g., using noisereduce).
  - Normalize volume and convert to standard format (e.g., 16kHz WAV).
- **Dependencies**: pydub, noisereduce, audio processing libraries.
- **Error Handling**: Fallback if cleaning fails; ensure output is valid audio.

### Transcription Module
- **Files**: `transcribe_audio.py`.
- **Purpose**: Convert speech in audio to written text.
- **Inputs**: Cleaned audio file path.
- **Outputs**: Plain text transcript.
- **Algorithm/Logic**:
  - Load Whisper model ("base" for balance of speed/accuracy).
  - Transcribe audio using `model.transcribe(audio_file)`.
  - Extract and return the "text" field; handle errors if no text detected.
- **Dependencies**: openai-whisper, torch (for GPU support if available).
- **Error Handling**: Raise exceptions for transcription failures; log errors.

### Summarization Module
- **Files**: `summarizer.py`.
- **Purpose**: Condense the transcript into a shorter, coherent summary.
- **Inputs**: Full text transcript.
- **Outputs**: Summarized text (detailed version).
- **Algorithm/Logic**:
  - Load BART summarization pipeline.
  - Split text into chunks (~1000 chars) to handle long inputs.
  - For each chunk, generate short and detailed summaries (max_length 150/300).
  - Combine summaries into a single output.
- **Dependencies**: transformers, torch.
- **Error Handling**: Fallback to original text if summarization fails.

### Classification Module
- **Files**: `classify_segments.py`.
- **Purpose**: Identify educational elements like questions and examples in the transcript.
- **Inputs**: Text transcript.
- **Outputs**: List of dictionaries with sentence, label ("question", "example", "statement"), and index.
- **Algorithm/Logic**:
  - Split text into sentences using regex.
  - For each sentence:
    - Use heuristics (e.g., check for "?" or interrogative words for questions; markers like "for example" for examples).
    - If uncertain and transformers available, use zero-shot classification with BART.
  - Extract questions and examples via helper functions.
- **Dependencies**: re, transformers (optional).
- **Error Handling**: Default to "statement" if classification fails.

### Storage Module
- **Files**: `database.py`.
- **Purpose**: Persist lecture data for retrieval and management.
- **Inputs**: Lecture metadata (title, transcript, summary, questions, examples, file paths).
- **Outputs**: Stored lecture objects; query results.
- **Algorithm/Logic**:
  - Use SQLAlchemy for SQLite DB if available; fallback to JSON file storage.
  - Define Lecture model with fields: id, title, transcript, summary, questions (JSON), examples (JSON), file_path, created_at.
  - Provide CRUD operations: add, query, delete.
- **Dependencies**: sqlalchemy, json, os.
- **Error Handling**: Graceful fallback to file-based storage.

### Output Generation Module
- **Files**: `pdf_generator.py`, `email_sender.py`.
- **Purpose**: Create shareable outputs like PDFs and emails.
- **Inputs**:
  - For PDF: Transcript, summary, questions, examples.
  - For Email: Recipient emails, subject, body, attachment (PDF).
- **Outputs**: PDF file path; sent email status.
- **Algorithm/Logic**:
  - PDF: Use ReportLab to generate a formatted document with sections for transcript, summary, Q&A.
  - Email: Use smtplib to send emails with PDF attachments; support bulk sending to student lists.
- **Dependencies**: reportlab, smtplib, email libraries.
- **Error Handling**: Handle SMTP failures; validate email formats.

### User Interface Module
- **Files**: `ui_streamlit.py`.
- **Purpose**: Provide an interactive web app for all user operations.
- **Inputs**: User actions (e.g., button clicks, file uploads, text inputs).
- **Outputs**: Displayed results, downloads, emails.
- **Algorithm/Logic**:
  - Use Streamlit tabs for recording/uploading.
  - Integrate all modules: Process audio, display results, manage emails/lectures.
  - Custom CSS for styling; session state for toggles.
- **Dependencies**: streamlit, all other modules.
- **Error Handling**: Show success/error messages; handle exceptions gracefully.

### Evaluation Module
- **Files**: `evaluate_accuracy.py`.
- **Purpose**: Measure system performance against reference data.
- **Inputs**: Reference transcripts/summaries/questions/examples; predicted outputs.
- **Outputs**: Metrics (WER for transcription, ROUGE for summarization, F1 for classification).
- **Algorithm/Logic**:
  - Compute WER using jiwer.
  - Compute ROUGE scores using rouge-score.
  - For classification, use sklearn to calculate F1, precision, recall based on binary labels.
- **Dependencies**: jiwer, rouge-score, sklearn.
- **Error Handling**: Handle missing data; provide macro-averaged scores.

This design ensures the system is robust, modular, and aligned with the project's goals of efficient lecture processing and dissemination.
