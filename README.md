# 📄 AI Resume Tailor

An AI-powered application that tailors your master resume to a specific job description (JD) using Large Language Models (LLMs) to increase ATS (Applicant Tracking System) compliance.

## 🌟 Features
- **Automatic JD Extraction**: Paste a job link, and the app extracts the job description automatically.
- **ATS Optimization**: Uses specialized prompting to integrate high-frequency keywords, action verbs, and quantifiable metrics.
- **Local & Cloud Flexibility**: Supports local Ollama instances or cloud-hosted Ollama APIs.
- **Professional PDF Export**: Generates clean, professional PDFs tailored for each company.
- **Company Tracking**: Keeps a history of tailored resumes indexed by company name for easy retrieval.

## 🏗️ Design Architecture

The project is built with a modular architecture to ensure scalability and ease of maintenance:

### 1. Frontend (Streamlit)
A lightweight web interface that manages the state of the tailoring process. It allows users to review the extracted JD and the tailored resume before finalizing the PDF.

### 2. JD Scraper (`utils/scraper.py`)
Uses `BeautifulSoup4` and `requests` with realistic browser headers to pull text content from job boards, with a fallback mechanism for manual JD input.

### 3. LLM Engine (`utils/llm.py`)
The core "intelligence" layer. It interacts with the Ollama API using a strictly engineered system prompt that enforces:
- **Keyword Density**: Extracting and injecting hard skills from the JD.
- **Action Verbs**: Converting passive duties into active achievements.
- **Fact Integrity**: Ensuring the AI does not hallucinate experience not found in the master resume.

### 4. PDF Pipeline (`utils/pdf_gen.py`)
A custom pipeline using `fpdf2` that parses the LLM's Markdown output and converts it into a structured PDF layout with professional headers, bullet points, and a sanitized character set to ensure cross-platform compatibility.

### 5. Persistence Layer (`utils/tracker.py`)
A JSON-based tracking system that maps company names to their generated PDF paths, allowing the user to maintain a library of all applications sent.

## 🚀 Getting Started

### Prerequisites
- **Ollama**: Install Ollama from [ollama.com](https://ollama.com).
- **Model**: Pull a model (e.g., `ollama pull llama3`).

### Installation
```bash
# Clone the repo
git clone <your-repo-url>
cd ai-resume-tailor

# Install dependencies
pip install -r requirements.txt
```

### Running the App
```bash
python -m streamlit run app.py
```

## 📖 Example Usage
1. **Upload**: Upload your `master_resume.md`.
2. **Link**: Paste a LinkedIn or Indeed job URL.
3. **Review**: Click "Extract Job Description" $\to$ Review/Edit the JD.
4. **Tailor**: Click "Tailor Resume" $\to$ Review the AI-generated version.
5. **Export**: Enter the company name (e.g., "Google") $\to$ Click "Generate & Save PDF".
6. **Track**: Find the resume later in the "Company History" sidebar.

## 🔮 Next Possible Integrations
- **Multi-Model Comparison**: Allow the user to generate 3 versions using different models (e.g., Llama 3, Mistral, Gemma) and pick the best one.
- **PDF Parsing**: Implement `PyPDF2` or `pdfplumber` to allow users to upload their master resume as a PDF instead of just Markdown/Text.
- **Custom Templates**: Support multiple CSS-based PDF templates (e.g., Modern, Classic, Academic).
- **Direct Job Board Integration**: Use official APIs (like LinkedIn API) for more reliable JD extraction.
- **Resume Score**: Implement a "Similarity Score" using cosine similarity (via Sentence-Transformers) to show how well the tailored resume matches the JD before exporting.
