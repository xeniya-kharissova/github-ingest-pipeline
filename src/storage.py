import logging

from psycopg2.extras import execute_values

from src.models import Repository

logger = logging.getLogger(__name__)
CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS github_repositories(
id              BIGINT PRIMARY KEY,
full_name       TEXT NOT NULL,
html_url        TEXT NOT NULL,
description     TEXT,
stars           INTEGER NOT NULL DEFAULT 0,
owner_login     TEXT NOT NULL,
license_name    TEXT,
repo_updated_at TIMESTAMPTZ,
ingested_at     TIMESTAMPTZ NOT NULL DEFAULT NOW(),
updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
"""

UPSERT_REPOS_SQL = """
INSERT INTO github_repositories
(id, full_name, html_url, description, stars, owner_login,
license_name, repo_updated_at)
VALUES %s
ON CONFLICT (id) DO UPDATE SET
full_name = EXCLUDED.full_name,
html_url = EXCLUDED.html_url,
description = EXCLUDED.description,
stars = EXCLUDED.stars,
owner_login = EXCLUDED.owner_login,
license_name = EXCLUDED.license_name,
repo_updated_at = EXCLUDED.repo_updated_at,
updated_at = NOW()
;
"""


def create_table(conn) -> None:
    with conn:
        with conn.cursor() as cur:
            cur.execute(CREATE_TABLE_SQL)


def upsert_repositories(conn, batch: list[Repository]) -> int:
    if not batch:
        logger.warning("Current batch is empty")
        return 0
    unique_items = list({item.id: item for item in batch}.values())
    rows = [
        (
            item.id,
            item.full_name,
            str(item.html_url),
            item.description,
            item.stars,
            item.owner_login,
            item.license_name,
            item.updated_at,
        )
        for item in unique_items
    ]

    with conn:
        with conn.cursor() as cur:
            execute_values(
                cur,
                UPSERT_REPOS_SQL,
                rows,
            )

    return len(rows)
