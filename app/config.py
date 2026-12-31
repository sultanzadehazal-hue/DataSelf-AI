import os
from dotenv import load_dotenv

load_dotenv()
AI_BASE_URL = os.getenv("AI_BASE_URL", "").strip().rstrip("/")
AI_API_KEY = os.getenv("AI_API_KEY", "").strip()
AI_MODEL = os.getenv("AI_MODEL", "").strip()


def cloud_ai_configured():
    placeholders = {
        "paste_your_api_key_here",
        "your_api_key",
        "changeme",
        "none",
        "null",
    }
    return bool(
        AI_BASE_URL
        and AI_API_KEY
        and AI_API_KEY.lower() not in placeholders
        and AI_MODEL
    )
