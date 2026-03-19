# classify_segments.py
import re

# Try to use transformers for better classification when available.
# If transformers not installed or fails, fall back to rule-based heuristics.
try:
    from transformers import pipeline
    _zsc = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")
    HAS_TRANSFORMERS = True
except Exception:
    _zsc = None
    HAS_TRANSFORMERS = False

# common example markers / phrases
_EXAMPLE_MARKERS = [
    r"\bfor example\b", r"\bfor instance\b", r"\be\.g\.\b", r"\bi\.e\.\b",
    r"\bexample\b", r"\bconsider\b", r"\bsuppose\b", r"\blet\s?s\b", r"\btake the case\b",
    r"\bimagine\b", r"\bassume\b", r"\bcase study\b", r"\bexample:\b"
]

_INTERROGATIVE_START = r'^(who|what|when|where|why|how|is|are|do|does|did|can|could|would|should|shall|will)\b'

_SENT_SPLIT_RE = re.compile(r'(?<=[\.\?\!])\s+')

def split_sentences(text):
    """Split text into sentences reasonably (keeps punctuation)."""
    if not text:
        return []
    # Normalize whitespace
    text = text.replace("\n", " ").strip()
    parts = _SENT_SPLIT_RE.split(text)
    # keep non-empty trimmed
    sentences = [p.strip() for p in parts if p and p.strip()]
    return sentences

def is_example_by_heuristic(sentence):
    s = sentence.lower()
    for pat in _EXAMPLE_MARKERS:
        if re.search(pat, s):
            return True
    # also phrases like "Consider the case" at start
    if re.match(r'^(consider|suppose|imagine|assume)\b', s):
        return True
    return False

def is_question_by_heuristic(sentence):
    s = sentence.strip()
    # question mark
    if "?" in s:
        return True
    # starts with interrogative words
    if re.match(_INTERROGATIVE_START, s.lower()):
        return True
    # sentences that start with "shall we", "let's", etc can be considered question-ish
    if re.match(r"^(shall we|let's|lets)\b", s.lower()):
        return True
    return False

def classify_sentence(sentence):
    """
    Return label: 'question' | 'example' | 'statement'
    Uses heuristic rules first; if transformers available and heuristics are uncertain,
    uses zero-shot classifier as a fallback.
    """
    if not sentence or not sentence.strip():
        return "statement"

    # Heuristic checks (fast)
    if is_question_by_heuristic(sentence):
        return "question"
    if is_example_by_heuristic(sentence):
        return "example"

    # If transformers available, try zero-shot classification for tricky cases
    if HAS_TRANSFORMERS and _zsc is not None:
        try:
            candidate_labels = ["question", "example", "statement"]
            out = _zsc(sentence, candidate_labels, multi_label=False)
            # out has 'labels' and 'scores'
            if out and "labels" in out and len(out["labels"]) > 0:
                top = out["labels"][0].lower()
                # ensure predictable mapping
                if top in candidate_labels:
                    return top
        except Exception:
            pass

    # Default
    return "statement"

def classify_text(text):
    """
    Classify all sentences in text. Returns list of dicts:
    [{'sentence': '...', 'label': 'question'|'example'|'statement', 'index': 0}, ...]
    """
    sentences = split_sentences(text)
    results = []
    for i, s in enumerate(sentences):
        label = classify_sentence(s)
        results.append({"index": i, "sentence": s, "label": label})
    return results

def extract_questions(classified):
    """Return list of sentences labelled as questions."""
    return [c for c in classified if c["label"] == "question"]

def extract_examples(classified):
    """Return list of sentences labelled as examples."""
    return [c for c in classified if c["label"] == "example"]

# Simple CLI test
if __name__ == "__main__":
    sample = ("What is a linked list? A linked list is a data structure. "
              "For example, consider nodes with pointers. Can we optimize it?")
    cls = classify_text(sample)
    for c in cls:
        print(c)
    print("Questions:", extract_questions(cls))
    print("Examples:", extract_examples(cls))