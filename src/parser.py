import json
import logging
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from src.models import Repository

logger = logging.getLogger(__name__)


def parse_repositories(raw_page: str, dlq_path: Path | None = None) -> list[Repository]:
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
    clean_records = []
    dlq_records = []
    for repo in items:
        if not isinstance(repo, dict):
            dlq_records.append(
                {"raw": repo, "errors": [{"msg": "Expected item to be a dict"}]}
            )
            continue
        try:
            license_name = (repo.get("license") or {}).get("name")
            owner_login = (repo.get("owner") or {}).get("login")
            candidate = {
                "id": repo.get("id"),
                "full_name": repo.get("full_name"),
                "html_url": repo.get("html_url"),
                "description": repo.get("description"),
                "stars": repo.get("stargazers_count"),
                "owner_login": owner_login,
                "license_name": license_name,
                "updated_at": repo.get("updated_at"),
            }
            valid_repo = Repository.model_validate(candidate)
            clean_records.append(valid_repo)
        except ValidationError as e:
            dlq_records.append({"raw": repo, "errors": e.errors(include_context=False)})
    if dlq_records:
        logger.warning(f"Invalid repos total on current page: {len(dlq_records)}")
        if dlq_path is not None:
            _write_dlq(dlq_records, dlq_path)
    return clean_records


def _write_dlq(dlq_records: list[dict[str, Any]], dlq_path: Path) -> None:
    dlq_path.parent.mkdir(parents=True, exist_ok=True)
    with open(dlq_path, mode="a", encoding="utf-8") as file:
        for record in dlq_records:
            file.write(json.dumps(record, ensure_ascii=False, default=str) + "\n")
