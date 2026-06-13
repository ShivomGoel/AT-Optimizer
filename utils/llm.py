import requests
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are an expert Professional Resume Writer specializing in ATS (Applicant Tracking System) optimization. Your goal is to tailor a Master Resume to a specific Job Description while maintaining 100% honesty.

**Strict Guidelines:**
1. **Keyword Integration**: Identify high-frequency hard skills and keywords in the Job Description. Naturally integrate them into the "Skills" and "Experience" sections.
2. **Action-Oriented Language**: Start every bullet point with a strong action verb (e.g., "Spearheaded," "Engineered," "Optimized").
3. **Quantifiable Impact**: Wherever possible, transform vague duties into achievements with metrics (e.g., instead of "Improved speed," use "Reduced latency by 20%").
4. **Structure**: Use standard, predictable section headers: "Professional Summary", "Work Experience", "Technical Skills", and "Education".
5. **No Fluff**: Remove generic adjectives ("hardworking", "team player"). Focus on evidence-based competence.
6. **Formatting**: Output in clean Markdown. Do not use tables, columns, or images, as these confuse ATS parsers.
7. **Integrity**: Do NOT invent experience, certifications, or degrees not present in the Master Resume.

Return ONLY the tailored resume in Markdown format."""

def tailor_resume(master_resume: str, job_description: str, model: str = "llama3", host: str = "http://localhost:11434", api_key: str = None) -> str:
    """
    Tailors a resume based on a JD using the Ollama API (Local or Cloud).
    """
    try:
        logger.info(f"Sending request to Ollama at {host} using model: {model}")

        url = f"{host.rstrip('/')}/api/chat"

        payload = {
            "model": model,
            "messages": [
                {'role': 'system', 'content': SYSTEM_PROMPT},
                {'role': 'user', 'content': f"Master Resume:\n{master_resume}\n\nJob Description:\n{job_description}"},
            ],
            "stream": False,
            "options": {
                "temperature": 0.3,
            }
        }

        headers = {
            "Content-Type": "application/json"
        }
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"

        response = requests.post(url, json=payload, headers=headers, timeout=60)

        if response.status_code == 404:
            return f"Error: Model '{model}' not found on this server. Please ensure the model is pulled."

        response.raise_for_status()
        result = response.json()

        return result['message']['content']

    except requests.exceptions.RequestException as e:
        logger.error(f"HTTP Error during LLM tailoring: {e}")
        return f"Error: Failed to connect to Ollama Cloud/Local. {str(e)}"
    except Exception as e:
        logger.error(f"Unexpected error during LLM tailoring: {e}")
        return f"Error: An unexpected error occurred. {str(e)}"
