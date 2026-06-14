import logging
import os
import subprocess
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

LATEX_TEMPLATE = r"""
\documentclass[9.5pt, letterpaper]{article}

\usepackage[
    ignoreheadfoot,
    top=1.4 cm,
    bottom=1.4 cm,
    left=1.8 cm,
    right=1.8 cm,
    footskip=0.8 cm,
]{geometry}

\usepackage{titlesec, tabularx, array, xcolor, enumitem, amsmath, hyperref, eso-pic, calc, bookmark, lastpage, changepage, paracol, ifthen, needspace, iftex}
\hypersetup{hidelinks}

\ifPDFTeX
    \input{glyphtounicode}
    \pdfgentounicode=1
    \usepackage[T1]{fontenc}
    \usepackage[utf8]{inputenc}
\fi

\usepackage{charter}

\raggedright
\AtBeginEnvironment{adjustwidth}{\partopsep0pt}
\pagestyle{empty}
\setcounter{secnumdepth}{0}
\setlength{\parindent}{0pt}
\setlength{\topskip}{0pt}
\setlength{\columnsep}{0.15cm}
\pagenumbering{gobble}

\titleformat{\section}{\needspace{4\baselineskip}\bfseries\large}{}{0pt}{}[\vspace{1pt}\titlerule]
\titlespacing{\section}{-1pt}{0.15 cm}{0.1 cm}

\renewcommand\labelitemi{$\vcenter{\hbox{\small$\bullet$}}$}

\newenvironment{highlights}{\begin{itemize}[topsep=0.03 cm,parsep=0.03 cm,partopsep=0pt,itemsep=0pt,leftmargin=0 cm + 10pt]}{\end{itemize}}
\newenvironment{onecolentry}{\begin{adjustwidth}{0 cm + 0.00001 cm}{0 cm + 0.00001 cm}}{\end{adjustwidth}}
\newenvironment{twocolentry}[2][]{\onecolentry\def\secondColumn{#2}\setcolumnwidth{\fill, 4.5 cm}\begin{paracol}{2}}{\switchcolumn \raggedleft \secondColumn \end{paracol}\endonecolentry}

\begin{document}

% ── HEADER ────────────────────────────────────────────────────────────────────
\begin{center}
    {\LARGE {CONTACT_NAME}}

    \vspace{2pt}

    {CONTACT_TAGLINE}

    \vspace{3pt}

    {CONTACT_LOCATION} \; | \;
    {CONTACT_EMAIL} \; | \;
    {CONTACT_PHONE} \; | \;
    {CONTACT_LINKEDIN} \; | \;
    {CONTACT_GITHUB}
\end{center}

\vspace{-0.1cm}

% ── EXPERIENCE ────────────────────────────────────────────────────────────────
\section{Work Experience}
{EXPERIENCE_BLOCK}

\vspace{0.2cm}

% ── EDUCATION ─────────────────────────────────────────────────────────────────
\section{Education}
{EDUCATION_BLOCK}

\vspace{0.2cm}

% ── SKILLS ────────────────────────────────────────────────────────────────────
\section{Core Skills}
\begin{onecolentry}
{SKILLS_BLOCK}
\end{onecolentry}

\end{document}
"""

def escape_latex(text: str) -> str:
    """Escapes LaTeX special characters."""
    if not text:
        return ""
    replacements = {
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    return text

def parse_structured_text(text: str):
    """Parses the AI's structured output into a dictionary."""
    sections = {}
    current_section = None
    lines = text.split('\n')

    for line in lines:
        line = line.strip()
        if not line:
            continue

        if line.startswith('[') and line.endswith(']'):
            current_section = line[1:-1].upper()
            sections[current_section] = []
        elif current_section:
            sections[current_section].append(line)

    return sections

def generate_pdf(structured_text: str, company_name: str, output_folder: str = "data/resumes") -> str:
    """
    Generates a professional PDF from structured text using a LaTeX template.
    Returns the path to the generated PDF.
    """
    try:
        sections = parse_structured_text(structured_text)

        # 1. Handle Contact Info
        contact_data = sections.get('CONTACT', [""] * 7)
        if len(contact_data) == 1:
            contact_parts = [p.strip() for p in contact_data[0].split('|')]
        else:
            contact_parts = [p.strip() for p in contact_data]

        while len(contact_parts) < 7:
            contact_parts.append("")

        # 2. Handle Experience
        exp_block = ""
        exp_lines = sections.get('EXPERIENCE', [])
        current_job_info = None
        current_job_bullets = []

        def add_job_to_block(job_info, bullets):
            nonlocal exp_block
            parts = [p.strip() for p in job_info.split('|')]
            company = escape_latex(parts[0]) if len(parts) > 0 else ""
            role = escape_latex(parts[1]) if len(parts) > 1 else ""
            location = escape_latex(parts[2]) if len(parts) > 2 else ""
            date = escape_latex(parts[3]) if len(parts) > 3 else ""

            # Desired format: \begin{twocolentry}{Date} \textbf{Role}, Company -- Location \end{twocolentry}
            company_role = f"\\textbf{{{role}}}, {company} \\; -- \\; {location}"
            res = f"\\begin{{twocolentry}}{{{date}}}\n    {company_role}\n\\end{{twocolentry}}\n"

            if bullets:
                current_list = []
                for b in bullets:
                    if b.strip().startswith(('-', '*')):
                        current_list.append(b)
                    else:
                        # Category Header
                        if current_list:
                            res += "\\begin{highlights}\n"
                            for bullet in current_list:
                                res += f"\\item {escape_latex(bullet.strip('- ').strip('* '))}\n"
                            res += "\\end{highlights}\n"
                            current_list = []
                        res += f"\\vspace{{0.1cm}}\n\\begin{{onecolentry}}\n    \\textit{{{escape_latex(b.strip())}}}\n\\end{{onecolentry}}\n\\vspace{{0.03cm}}\n"

                if current_list:
                    res += "\\begin{highlights}\n"
                    for bullet in current_list:
                        res += f"\\item {escape_latex(bullet.strip('- ').strip('* '))}\n"
                    res += "\\end{highlights}\n"
            exp_block += res + "\\vspace{0.1cm}\n"

        for line in exp_lines:
            if '|' in line:
                if current_job_info:
                    add_job_to_block(current_job_info, current_job_bullets)
                current_job_info = line
                current_job_bullets = []
            else:
                current_job_bullets.append(line)

        if current_job_info:
            add_job_to_block(current_job_info, current_job_bullets)

        # 3. Handle Education
        edu_block = ""
        edu_lines = sections.get('EDUCATION', [])
        for line in edu_lines:
            if '|' in line:
                parts = [p.strip() for p in line.split('|')]
                degree = escape_latex(parts[0]) if len(parts) > 0 else ""
                date = escape_latex(parts[1]) if len(parts) > 1 else ""
                inst = escape_latex(parts[2]) if len(parts) > 2 else ""
                gpa = escape_latex(parts[3]) if len(parts) > 3 else ""

                inst_gpa = f"{inst} \\; -- \\; GPA: {gpa}" if gpa else inst

                # To prevent wrapping issues and ensure it's on another line if too long,
                # we use a simple logic: if the combination is long, we force a line break.
                if len(degree + inst_gpa) > 60:
                    content = f"\\textbf{{{degree}}} \\\\ {inst_gpa}"
                else:
                    content = f"\\textbf{{{degree}}}, {inst_gpa}"

                edu_block += f"\\begin{{twocolentry}}{{{date}}}\n    {content}\n\\end{{twocolentry}}\n"
                edu_block += "\\vspace{0.2cm}\n"

        # 4. Handle Skills
        skills_block = ""
        skills_lines = sections.get('SKILLS', [])
        for line in skills_lines:
            if ':' in line:
                cat, vals = line.split(':', 1)
                skills_block += f"\\textbf{{{escape_latex(cat.strip())}}}: {escape_latex(vals.strip())} \\\\[2pt]\n"

        # Assemble LaTeX
        def format_href(url, display_text=None):
            if not url: return ""
            target = url.strip()
            text = escape_latex(display_text if display_text else target)
            return f"\\href{{{target}}}{{{text}}}"

        full_latex = LATEX_TEMPLATE.replace('{CONTACT_NAME}', escape_latex(contact_parts[0]))
        full_latex = full_latex.replace('{CONTACT_TAGLINE}', escape_latex(contact_parts[1]))
        full_latex = full_latex.replace('{CONTACT_LOCATION}', escape_latex(contact_parts[2]))

        email = contact_parts[3]
        full_latex = full_latex.replace('{CONTACT_EMAIL}', format_href(f"mailto:{email}", email))

        full_latex = full_latex.replace('{CONTACT_PHONE}', escape_latex(contact_parts[4]))

        linkedin = contact_parts[5]
        full_latex = full_latex.replace('{CONTACT_LINKEDIN}', format_href(linkedin))

        github = contact_parts[6]
        full_latex = full_latex.replace('{CONTACT_GITHUB}', format_href(github))

        full_latex = full_latex.replace('{EXPERIENCE_BLOCK}', exp_block)
        full_latex = full_latex.replace('{EDUCATION_BLOCK}', edu_block)
        full_latex = full_latex.replace('{SKILLS_BLOCK}', skills_block)

        os.makedirs(output_folder, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        base_filename = f"{company_name.replace(' ', '_')}_{timestamp}"
        tex_filepath = os.path.join(output_folder, f"{base_filename}.tex")
        pdf_filepath = os.path.join(output_folder, f"{base_filename}.pdf")

        with open(tex_filepath, "w", encoding="utf-8") as f:
            f.write(full_latex)

        try:
            logger.info(f"Attempting to compile LaTeX to PDF: {tex_filepath}")
            for _ in range(2):
                result = subprocess.run(
                    ["pdflatex", "-interaction=nonstopmode", "-output-directory", output_folder, tex_filepath],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    timeout=120
                )
                if result.returncode != 0:
                    logger.error(f"pdflatex failed: {result.stdout}")
                    break

            if os.path.exists(pdf_filepath):
                return pdf_filepath
            else:
                raise RuntimeError("PDF file not created by pdflatex.")

        except (subprocess.CalledProcessError, FileNotFoundError, RuntimeError) as e:
            logger.warning(f"LaTeX compilation failed: {e}. Returning .tex file instead.")
            return tex_filepath

    except Exception as e:
        logger.error(f"Error generating LaTeX PDF: {e}")
        raise e
