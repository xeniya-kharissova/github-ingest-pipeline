import logging
from collections.abc import Iterator

import requests

logger = logging.getLogger(__name__)


def fetch_pages(
    token: str, query: str = "language:python", per_page: int = 3, max_pages: int = 3
) -> Iterator[str]:
    if not 0 < per_page <= 100:
        logger.error("Per_page must be between 0 and 100")
        raise ValueError("Per_page must be between 0 and 100")
    if max_pages <= 0:
        logger.error("Max_pages must be more than 0")
        raise ValueError("Max_pages must be more than 0")
    url = "https://api.github.com/search/repositories"
    params = {"q": query, "sort": "stars", "per_page": per_page}
    with requests.Session() as session:
        session.headers.update(
            {
                "Accept": "application/vnd.github+json",
                "Authorization": f"Bearer {token}",
            }
        )

        for _g in range(max_pages):
            response = session.get(
                url,
                params=params,
                timeout=(5, 15),
            )
            limit = response.headers.get("X-RateLimit-Limit")
            current_limit = response.headers.get("X-RateLimit-Remaining")
            logger.info(
                f"STATUS CODE: {response.status_code} | Remaining: {current_limit} / {limit} | Response length: {len(response.text)} "
            )
            yield response.text
            next_link = response.links.get("next")
            url = next_link["url"] if next_link else None
            params = None
            if not url:
                logger.info("No more pages available")
                break
