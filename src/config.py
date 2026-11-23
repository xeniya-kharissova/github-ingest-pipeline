import os

from dotenv import load_dotenv


def load_github_token() -> str:
    load_dotenv()
    token = os.getenv("GITHUB_TOKEN")
    if token is None or not token.strip():
        raise ValueError("Failed to get GITHUB_TOKEN from .env file")
    return token.strip()

    
