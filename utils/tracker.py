import json
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TRACKING_FILE = "data/tracking.json"

def load_tracking():
    """Loads the company tracking data from JSON."""
    if not os.path.exists(TRACKING_FILE):
        return {}
    try:
        with open(TRACKING_FILE, 'r') as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Error loading tracking file: {e}")
        return {}

def save_tracking(company_name: str, pdf_path: str):
    """Saves the mapping of company to PDF path."""
    data = load_tracking()
    data[company_name] = pdf_path
    try:
        os.makedirs(os.path.dirname(TRACKING_FILE), exist_ok=True)
        with open(TRACKING_FILE, 'w') as f:
            json.dump(data, f, indent=4)
    except Exception as e:
        logger.error(f"Error saving tracking file: {e}")
