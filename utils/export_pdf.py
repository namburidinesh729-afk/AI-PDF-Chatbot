from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph
from xml.sax.saxutils import escape


def create_pdf(text, filename):
    """
    Creates a PDF from the given text.

    Parameters:
        text (str): Content to write.
        filename (str): Output PDF filename.
    """

    document = SimpleDocTemplate(filename)
    styles = getSampleStyleSheet()

    story = []

    for line in text.split("\n"):
        # ReportLab paragraphs parse a small XML-like markup language. Escape
        # AI-generated text so labels such as "<Question>" remain plain text
        # instead of being treated as malformed markup.
        safe_line = escape(line) or "&nbsp;"
        story.append(Paragraph(safe_line, styles["BodyText"]))

    document.build(story)

    return filename
