import logging
from fpdf import FPDF
import os
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ResumePDF(FPDF):
    def __init__(self):
        super().__init__()
        self.set_auto_page_break(auto=True, margin=15)

    def header_section(self, text):
        self.set_font("Helvetica", "B", 16)
        self.cell(0, 10, text, ln=True, align="C")
        self.ln(5)

    def section_title(self, title):
        self.set_font("Helvetica", "B", 12)
        self.set_fill_color(200, 200, 200)
        self.cell(0, 10, title, ln=True, fill=True)
        self.ln(2)

    def content_text(self, text):
        self.set_font("Helvetica", "", 11)
        self.multi_cell(0, 6, text)
        self.ln(2)

    def bullet_point(self, text):
        self.set_font("Helvetica", "", 11)
        # Adding a bullet point (•) manually
        self.set_x(15)
        self.cell(5, 6, chr(149), ln=0)
        self.multi_cell(0, 6, text)
        self.ln(1)

def sanitize_text(text: str) -> str:
    """
    Replaces common Unicode characters that are not supported by the
    standard Helvetica font in FPDF2 with their ASCII equivalents.
    """
    replacements = {
        "–": "-", # en dash
        "—": "--", # em dash
        "‘": "'",  # left single quote
        "’": "'",  # right single quote
        "“": '"',  # left double quote
        "”": '"',  # right double quote
        "•": "•",  # bullet (FPDF2's Helvetica might still struggle, but we'll check)
    }
    for unicode_char, ascii_char in replacements.items():
        text = text.replace(unicode_char, ascii_char)
    return text

def generate_pdf(markdown_text: str, company_name: str, output_folder: str = "data/resumes") -> str:
    """
    Generates a professional PDF from tailored text using FPDF2.
    Since we aren't using a full Markdown renderer, we'll use basic logic
    to detect headers and bullet points.
    """
    try:
        pdf = ResumePDF()
        pdf.add_page()

        lines = markdown_text.split('\n')

        # Simple "Markdown-ish" parsing
        for line in lines:
            line = line.strip()
            if not line:
                pdf.ln(2)
                continue

            # Sanitize unicode characters to avoid font errors
            line = sanitize_text(line)

            if line.startswith('# '): # H1
                pdf.header_section(line.replace('# ', ''))
            elif line.startswith('## ') or line.startswith('### '): # H2/H3
                pdf.section_title(line.replace('#', '').strip())
            elif line.startswith('- ') or line.startswith('* '): # Bullet
                pdf.bullet_point(line[2:])
            else:
                # Handle bold markers **text** inside regular lines
                clean_text = line.replace('**', '')
                pdf.content_text(clean_text)

        os.makedirs(output_folder, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{company_name.replace(' ', '_')}_{timestamp}.pdf"
        filepath = os.path.join(output_folder, filename)

        pdf.output(filepath)
        logger.info(f"PDF successfully generated at {filepath}")
        return filepath

    except Exception as e:
        logger.error(f"Error generating PDF: {e}")
        raise e
