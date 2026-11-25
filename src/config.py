import logging
import os

from dotenv import load_dotenv

logger = logging.getLogger(__name__)


def load_github_token() -> str:
    load_dotenv()
    token = os.getenv("GITHUB_TOKEN")
    if token is None or not token.strip():
        logger.error("Failed to get GITHUB_TOKEN from .env file")
        raise ValueError("Failed to get GITHUB_TOKEN from .env file")
    logger.info("GITHUB_TOKEN extracted successfully")
    return token.strip()
