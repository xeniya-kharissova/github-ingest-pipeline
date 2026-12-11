import logging
from collections.abc import Iterator
from pathlib import Path

import psycopg2

from src.client import fetch_pages
from src.config import load_database_url, load_github_token
from src.logger import logs_config
from src.parser import parse_repositories
from src.storage import create_table, upsert_repositories
from src.utils import chunked


def iter_repositories(token: str, dlq_path: Path) -> Iterator:
    page_number = 0
    repo_number = 0
    for raw_page in fetch_pages(token):
        page_number += 1
        logger.info(f"Page {page_number} is fetched")
        page_data = parse_repositories(raw_page, dlq_path)
        logger.info(f"Repos on current page : {len(page_data)}")
        for repo in page_data:
            repo_number += 1
            logger.info(
                f'"id": {repo.id} | '
                f'"full_name": {repo.full_name} | '
                f'"html_url": {repo.html_url} | '
                f'"description": {repo.description} | '
                f'"stars": {repo.stars} | '
                f'"owner_login": {repo.owner_login} | '
                f'"license_name": {repo.license_name}'
            )
            yield repo
    logger.info(f"Total: {page_number} pages, {repo_number} repos")


logger = logging.getLogger(__name__)
if __name__ == "__main__":
    logs_config()

    BASEDIR = Path(__file__).resolve().parent
    output_dir = BASEDIR / "output"
    dlq_path = output_dir / "errors.jsonl"
    output_dir.mkdir(parents=True, exist_ok=True)
    token = load_github_token()
    conn = psycopg2.connect(load_database_url())
    try:
        create_table(conn)
        for batch in chunked(iter_repositories(token, dlq_path)):
            upsert_repositories(conn, batch)

    finally:
        conn.close()
