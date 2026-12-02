
from io import BytesIO

from docx import Document
from docx.shared import Pt

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    ListFlowable,
    ListItem
)


def export_to_docx(project_name, document_type, content):
    """Export document content as a Word file."""

    doc = Document()

    doc.add_heading(project_name, level=0)
    doc.add_heading(document_type, level=1)

    for line in content.splitlines():

        line = line.strip()

        if not line:
            continue

        if line.startswith("### "):
            doc.add_heading(line[4:], level=3)

        elif line.startswith("## "):
            doc.add_heading(line[3:], level=2)

        elif line.startswith("# "):
            doc.add_heading(line[2:], level=1)

        elif line.startswith("- ") or line.startswith("* "):
            doc.add_paragraph(
                line[2:],
                style="List Bullet"
            )

        elif line.startswith("**") and line.endswith("**"):
            paragraph = doc.add_paragraph()
            run = paragraph.add_run(line.strip("*"))
            run.bold = True

        else:
            paragraph = doc.add_paragraph(line)
            paragraph.paragraph_format.space_after = Pt(6)

    output = BytesIO()
    doc.save(output)
    output.seek(0)

    return output.getvalue()


def export_to_pdf(project_name, document_type, content):
    """Export document content as a PDF file."""

    output = BytesIO()

    pdf = SimpleDocTemplate(
        output,
        pagesize=A4,
        rightMargin=0.65 * inch,
        leftMargin=0.65 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch
    )

    styles = getSampleStyleSheet()

    styles.add(
        ParagraphStyle(
            name="DocumentTitle",
            parent=styles["Title"],
            fontSize=20,
            leading=26,
            textColor=colors.darkblue,
            alignment=TA_LEFT,
            spaceAfter=16
        )
    )

    story = []

    story.append(
        Paragraph(project_name, styles["DocumentTitle"])
    )

    story.append(
        Paragraph(document_type, styles["Heading1"])
    )

    story.append(Spacer(1, 12))

    for line in content.splitlines():

        line = line.strip()

        if not line:
            story.append(Spacer(1, 6))
            continue

        safe_line = (
            line.replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
        )

        if line.startswith("### "):
            story.append(
                Paragraph(safe_line[4:], styles["Heading3"])
            )

        elif line.startswith("## "):
            story.append(
                Paragraph(safe_line[3:], styles["Heading2"])
            )

        elif line.startswith("# "):
            story.append(
                Paragraph(safe_line[2:], styles["Heading1"])
            )

        elif line.startswith("- ") or line.startswith("* "):
            story.append(
                Paragraph("• " + safe_line[2:], styles["BodyText"])
            )

        else:
            story.append(
                Paragraph(safe_line, styles["BodyText"])
            )

            story.append(Spacer(1, 5))

    pdf.build(story)

    output.seek(0)

    return output.getvalue()
