# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Development Commands

- Install dependencies: `pip install -r requirements.txt`
- Run the application: `python -m streamlit run app.py`

## Architecture Overview

The application is a modular AI-powered resume tailor designed to optimize resumes for ATS compliance using LLMs.

### Core Components
- **Frontend (`app.py`)**: A Streamlit web interface managing the tailoring workflow (JD extraction $\to$ Review $\to$ Tailoring $\to$ PDF Export).
- **JD Scraper (`utils/scraper.py`)**: Handles job description extraction from URLs using `BeautifulSoup4` and `requests`.
- **LLM Engine (`utils/llm.py`)**: Interacts with the Ollama API to transform a master resume into a tailored version based on the extracted JD, focusing on keyword density and action verbs.
- **PDF Pipeline (`utils/pdf_gen.py`)**: Converts LLM Markdown output into professional PDFs using `fpdf2`.
- **Persistence Layer (`utils/tracker.py`)**: Manages a JSON-based tracking system (`data/tracking.json`) that maps company names to their generated resume PDFs.

### Data Flow
1. User provides a master resume and a job URL.
2. `utils/scraper.py` extracts the JD.
3. `utils/llm.py` processes the resume and JD to create a tailored version.
4. `utils/pdf_gen.py` generates a PDF from the tailored text.
5. `utils/tracker.py` logs the entry and file path for future retrieval.
