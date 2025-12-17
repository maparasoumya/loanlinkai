from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
import io
from datetime import datetime


def create_sanction_pdf(application: dict) -> bytes:
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    c.setFont("Helvetica-Bold", 18)
    c.drawString(72, 800, "Loan Sanction Letter")

    c.setFont("Helvetica", 12)
    left = 72
    top = 760
    c.drawString(left, top, f"Application ID: {application.get('id')}")
    c.drawString(left, top - 20, f"Applicant: {application.get('full_name')}")
    c.drawString(left, top - 40, f"Loan Amount: ₹{application.get('loan_amount')}")
    c.drawString(left, top - 60, f"Interest Rate: {application.get('interest_rate')}% p.a.")
    c.drawString(left, top - 80, f"Monthly EMI: ₹{application.get('monthly_payment')}")
    c.drawString(left, top - 120, "Sanctioned By: LoanLink AI Underwriting Team")
    c.drawString(left, top - 140, f"Sanction Date: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}")

    # Add explanation if present
    explanation = application.get('ai_recommendation') or application.get('explanation')
    if explanation:
        c.setFont("Helvetica-Bold", 14)
        c.drawString(left, top - 180, "Underwriting Notes:")
        c.setFont("Helvetica", 11)
        text = c.beginText(left, top - 200)
        for line in str(explanation).split('\n'):
            text.textLine(line)
        c.drawText(text)

    c.showPage()
    c.save()
    buf.seek(0)
    return buf.read()
