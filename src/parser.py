import json
import logging
from typing import Any

logger = logging.getLogger(__name__)


def parse_repositories(raw_page: str) -> list[dict[str, Any]]:
    try:
        payload = json.loads(raw_page)
    except json.JSONDecodeError as e:
        logger.error(f"Failed to decode JSON: {e}")
        raise
    if not isinstance(payload, dict):
        logger.error("API contract violation: 'payload' must be a dictionary")
        raise ValueError("Expected JSON object at root")
    items = payload.get("items")
    if not isinstance(items, list):
        logger.error("API contract violation: 'items' must be a list")
        raise ValueError("Expected 'items' to be a list")
    clean_data = []
    for repo in items:
        license_name = (repo.get("license") or {}).get("name")
        owner_login = (repo.get("owner") or {}).get("login")
        clean_data.append(
            {
                "id": repo.get("id"),
                "full_name": repo.get("full_name"),
                "html_url": repo.get("html_url"),
                "description": repo.get("description"),
                "stars": repo.get("stargazers_count"),
                "owner_login": owner_login,
                "license_name": license_name,
            }
        )
    return clean_data
