import requests
from bs4 import BeautifulSoup
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def extract_jd(url: str) -> str:
    """
    Extracts the job description text from a given URL.
    """
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept-Language': 'en-US,en;q=0.9',
    }

    try:
        logger.info(f"Fetching JD from {url}...")
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, 'html.parser')

        # Common containers for job descriptions
        # These are heuristic-based; different sites use different tags.
        potential_containers = [
            soup.find('div', {'id': 'jobDescription'}),
            soup.find('div', {'class': 'job-description'}),
            soup.find('section', {'id': 'job-details'}),
            soup.find('article'),
            soup.find('main')
        ]

        content = ""
        for container in potential_containers:
            if container:
                content = container.get_text(separator='\n').strip()
                break

        # Fallback: If no common container is found, take the body text
        if not content:
            logger.info("No specific JD container found, extracting all body text.")
            content = soup.body.get_text(separator='\n').strip() if soup.body else ""

        return content

    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching JD: {e}")
        return f"Error: Could not retrieve job description from the provided link. {str(e)}"
