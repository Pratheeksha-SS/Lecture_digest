import os

EMAIL_LIST_FILE = "student_emails.txt"

def save_email(email):
    """Add a new email to the student list"""
    with open(EMAIL_LIST_FILE, "a", encoding="utf-8") as f:
        f.write(email.strip() + "\n")

def get_all_emails():
    """Return all saved student emails"""
    if not os.path.exists(EMAIL_LIST_FILE):
        return []
    with open(EMAIL_LIST_FILE, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]

def clear_email_list():
    """Remove all saved emails"""
    if os.path.exists(EMAIL_LIST_FILE):
        os.remove(EMAIL_LIST_FILE)
