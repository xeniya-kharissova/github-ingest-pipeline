import logging
from collections.abc import Iterator

import requests

from src.decorators import retry

logger = logging.getLogger(__name__)


@retry(retries=3, delay=2)
def _fetch_page(
    session: requests.Session, url: str, params: dict[str, str | int] | None = None
) -> requests.Response:
    response = session.get(
        url,
        params=params,
        timeout=(5, 15),
    )
    limit = response.headers.get("X-RateLimit-Limit")
    current_limit = response.headers.get("X-RateLimit-Remaining")
    logger.info(
        f"STATUS CODE: {response.status_code} |  Response length: {len(response.text)}"
    )
    if limit and current_limit:
        logger.info(f"Remaining: {current_limit} / {limit} | ")
    response.raise_for_status()
    return response


def fetch_pages(
    token: str,
    query: str = "language:python",
    per_page: int = 3,
    max_pages: int = 3,
    session: requests.Session | None = None,
) -> Iterator[str]:
    if not 0 < per_page <= 100:
        logger.error("Per_page must be between 1 and 100")
        raise ValueError("Per_page must be between 1 and 100")
    if max_pages <= 0:
        logger.error("Max_pages must be more than 0")
        raise ValueError("Max_pages must be more than 0")
    url = "https://api.github.com/search/repositories"
    params = {"q": query, "sort": "stars", "per_page": per_page}
    owns_session = session is None
    if owns_session:
        session = requests.Session()
    try:
        session.headers.update(
            {
                "Accept": "application/vnd.github+json",
                "Authorization": f"Bearer {token}",
            }
        )

        for _ in range(max_pages):
            response = _fetch_page(session, url, params)
            yield response.text
            next_link = response.links.get("next")
            url = next_link["url"] if next_link else None
            params = None
            if not url:
                logger.info("No more pages available")
                break
    finally:
        if owns_session:
            session.close()
