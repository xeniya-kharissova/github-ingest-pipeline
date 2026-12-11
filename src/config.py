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


def load_database_url() -> str:
    load_dotenv()
    db_url = os.getenv("DATABASE_URL")
    if db_url is None or not db_url.strip():
        logger.error("Failed to get DATABASE_URL from .env file")
        raise ValueError("Failed to get DATABASE_URL from .env file")
    logger.info("DATABASE_URL extracted successfully")
    return db_url.strip()
