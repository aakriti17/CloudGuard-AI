import os
from datetime import datetime
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet


def generate_pdf(report_data):

    os.makedirs("reports", exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    file_path = f"reports/report_{timestamp}.pdf"

    pdf = SimpleDocTemplate(file_path)

    styles = getSampleStyleSheet()

    elements = []

    elements.append(Paragraph("<b>CloudGuard AI Security Report</b>", styles["Title"]))

    for bucket in report_data:

        elements.append(Paragraph("<br/>", styles["Normal"]))
        elements.append(Paragraph(f"<b>Bucket Name:</b> {bucket['bucket_name']}", styles["Normal"]))
        elements.append(Paragraph(f"Public Access : {bucket['public_access']}", styles["Normal"]))
        elements.append(Paragraph(f"Encryption : {bucket['encryption']}", styles["Normal"]))
        elements.append(Paragraph(f"Versioning : {bucket['versioning']}", styles["Normal"]))
        elements.append(Paragraph(f"Logging : {bucket['logging']}", styles["Normal"]))
        elements.append(Paragraph(f"Risk Score : {bucket['risk_score']}/100", styles["Normal"]))
        elements.append(Paragraph(f"Severity : {bucket['severity']}", styles["Normal"]))

        elements.append(Paragraph("<b>Recommendations:</b>", styles["Heading2"]))

        if bucket["recommendations"]:
            for rec in bucket["recommendations"]:
                elements.append(Paragraph(f"• {rec}", styles["Normal"]))
        else:
            elements.append(Paragraph("No security issues found.", styles["Normal"]))

    pdf.build(elements)

    print(f"\n✅ PDF Report Generated: {file_path}")