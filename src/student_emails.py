# student_emails.py
import os
import json

# File path for storing student emails
EMAIL_LIST_FILE = "data/student_emails.json"


def _load_emails():
    """Load all student emails from file."""
    if not os.path.exists(EMAIL_LIST_FILE):
        return []
    try:
        with open(EMAIL_LIST_FILE, "r") as f:
            return json.load(f)
    except Exception:
        return []


def _save_emails(emails):
    """Save updated email list to file."""
    os.makedirs("data", exist_ok=True)
    with open(EMAIL_LIST_FILE, "w") as f:
        json.dump(emails, f, indent=4)


def save_email(email):
    """Add a new email if it doesn’t already exist."""
    emails = _load_emails()
    if email not in emails:
        emails.append(email)
        _save_emails(emails)


def get_all_emails():
    """Return the full list of saved emails."""
    return _load_emails()


def clear_email_list():
    """Remove all saved student emails."""
    _save_emails([])


def remove_email(email):
    """Delete a single email address from the list."""
    emails = _load_emails()
    if email in emails:
        emails.remove(email)
        _save_emails(emails)
