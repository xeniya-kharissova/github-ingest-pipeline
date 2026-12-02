import logging

from src.client import fetch_pages
from src.config import load_github_token
from src.logger import logs_config
from src.parser import parse_repositories

logger = logging.getLogger(__name__)
if __name__ == "__main__":
    logs_config()
    page_number = 0
    repo_number = 0
    for page in fetch_pages(load_github_token()):
        page_number += 1
        logger.info(f"Page {page_number} is fetched")
        page_data = parse_repositories(page)
        logger.info(f"Repos on current page : {len(page_data)}")
        for repo in page_data:
            repo_number += 1
            logger.info(
                f'"id": {repo.get("id")} | '
                f'"full_name": {repo.get("full_name")} | '
                f'"html_url": {repo.get("html_url")} | '
                f'"description": {repo.get("description")} | '
                f'"stars": {repo.get("stars")} | '
                f'"owner_login": {repo.get("owner_login")} | '
                f'"license_name": {repo.get("license_name")}'
            )

    logger.info(f"Total: {page_number} pages, {repo_number} repos")
