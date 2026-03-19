# pdf_generator.py
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
import os

def create_pdf(transcript, summary, questions=None, examples=None, folder="outputs"):
    if not os.path.exists(folder):
        os.makedirs(folder)

    pdf_path = os.path.join(folder, "Lecture_Digest.pdf")
    doc = SimpleDocTemplate(pdf_path, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph("<b>🎧 LECTURE DIGEST</b>", styles["Title"]))
    elements.append(Spacer(1, 12))
    elements.append(Paragraph("<b>📝 TRANSCRIPT:</b>", styles["Heading2"]))
    elements.append(Paragraph(transcript.replace("\n", "<br/>"), styles["Normal"]))
    elements.append(Spacer(1, 12))
    elements.append(Paragraph("<b>✍️ SUMMARY:</b>", styles["Heading2"]))
    elements.append(Paragraph(summary.replace("\n", "<br/>"), styles["Normal"]))

    if questions:
        elements.append(Spacer(1, 12))
        elements.append(Paragraph("<b>❓ DETECTED QUESTIONS:</b>", styles["Heading2"]))
        for q in questions:
            elements.append(Paragraph(f"• {q}", styles["Normal"]))

    if examples:
        elements.append(Spacer(1, 12))
        elements.append(Paragraph("<b>💡 DETECTED EXAMPLES:</b>", styles["Heading2"]))
        for ex in examples:
            elements.append(Paragraph(f"• {ex}", styles["Normal"]))

    doc.build(elements)
    return pdf_path
