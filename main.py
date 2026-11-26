import logging

from src.client import fetch_pages
from src.config import load_github_token
from src.logger import logs_config

logger = logging.getLogger(__name__)
if __name__ == "__main__":
    logs_config()
    page_number = 0
    for page in fetch_pages(load_github_token()):
        page_number += 1
        logger.info(f"Page {page_number} is fetched")
    logger.info(f"Total: {page_number} pages")
