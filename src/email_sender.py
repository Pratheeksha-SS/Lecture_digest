import smtplib
from email.message import EmailMessage
import os

# --- ✉️ Your Gmail credentials ---
EMAIL_ADDRESS = "pratheeksha@gmail.com"
EMAIL_PASSWORD = "ulbo ocdr olfk vvvy"  # ← App password from Google (16 chars, not your real password)

def send_email(receiver_email, subject, body, attachment_path=None):
    """
    Sends an email with optional PDF attachment.
    """
    try:
        msg = EmailMessage()
        msg["From"] = EMAIL_ADDRESS
        msg["To"] = receiver_email
        msg["Subject"] = subject
        msg.set_content(body)

        # --- 📎 Attach PDF if provided ---
        if attachment_path and os.path.exists(attachment_path):
            with open(attachment_path, "rb") as f:
                file_data = f.read()
                file_name = os.path.basename(attachment_path)
            msg.add_attachment(
                file_data,
                maintype="application",
                subtype="pdf",
                filename=file_name
            )

        # --- 📤 Send email through Gmail’s SMTP server ---
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            smtp.send_message(msg)

        print("✅ Email sent successfully!")

    except Exception as e:
        print(f"⚠️ Email could not be sent automatically. Please check SMTP credentials or internet connection.\nError: {e}")
