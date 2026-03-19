# src/summarizer.py
from transformers import pipeline

# Load summarization model once
summarizer = pipeline("summarization", model="facebook/bart-large-cnn")

def summarize_text(text):
    """
    Returns both short and detailed summaries of the given text.
    """
    max_chunk = 1000
    text = text.replace("\n", " ")

    # Split text into chunks
    paragraphs = []
    while len(text) > 0:
        if len(text) > max_chunk:
            split_point = text[:max_chunk].rfind('.')
            if split_point == -1:
                split_point = max_chunk
            paragraphs.append(text[:split_point+1])
            text = text[split_point+1:]
        else:
            paragraphs.append(text)
            break

    short_summaries = []
    detailed_summaries = []

    for p in paragraphs:
        # Short summary (more concise)
        short_sum = summarizer(p, max_length=150, min_length=50, do_sample=False)
        short_summaries.append(short_sum[0]['summary_text'])

        # Detailed summary (more explanation)
        long_sum = summarizer(p, max_length=300, min_length=100, do_sample=False)
        detailed_summaries.append(long_sum[0]['summary_text'])

    short_summary = " ".join(short_summaries)
    detailed_summary = " ".join(detailed_summaries)
    return detailed_summary
