import logging

import requests

logger = logging.getLogger(__name__)


def get_client_request(token: str, per_page: int = 2) -> str:
    with requests.Session() as session:
        session.headers.update(
            {
                "Accept": "application/vnd.github+json",
                "Authorization": f"Bearer {token}",
            }
        )
        response = session.get(
            "https://api.github.com/search/repositories",
            params={"q": "language:python", "sort": "stars", "per_page": per_page},
            timeout=(5, 15),
        )
        logger.info(f"STATUS CODE: {response.status_code}")
        limit = response.headers.get("X-RateLimit-Limit")
        current_limit = response.headers.get("X-RateLimit-Remaining")
        logger.info(f"Remaining: {current_limit} / {limit}")
        logger.info(f"Response length: {len(response.text)}")
        return response.text
