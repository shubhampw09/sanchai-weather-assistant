import os
from dotenv import load_dotenv

load_dotenv()

def _csv(name: str, default: str = "") -> list[str]:
    raw = os.getenv(name, default)
    return [x.strip() for x in raw.split(",") if x.strip()]

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini")

APP_NAME = os.getenv("APP_NAME", "SanchAI Weather Assistant")
APP_URL = os.getenv("APP_URL", "http://localhost:5173")

ALLOWED_ORIGINS = _csv("ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
