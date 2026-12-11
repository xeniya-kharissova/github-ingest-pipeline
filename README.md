# github-ingest-pipeline

Fetches repositories from the GitHub Search API and loads them into a PostgreSQL
database (Neon) in batches.

[![CI](https://github.com/xeniya-kharissova/github-ingest-pipeline/actions/workflows/ci.yml/badge.svg)](https://github.com/xeniya-kharissova/github-ingest-pipeline/actions)

## Architecture

| File | Responsibility |
| :--- | :--- |
| `src/client.py` | Opens an HTTP session and paginates over search results within `per_page` / `max_pages` limits. Retries retryable responses via `@retry` with exponential backoff (3 attempts by default), honouring `Retry-After` when the server sends one. |
| `src/parser.py` | Deserializes the raw response, rejects broken JSON and empty payloads (fail fast), and routes invalid records to the DLQ file instead of stopping the run. |
| `src/models.py` | Defines the `Repository` data contract with Pydantic: required fields are validated, unknown fields are ignored. |
| `src/storage.py` | Creates the table (DDL) and writes rows with an idempotent UPSERT: an existing `id` updates the row instead of failing, so re-runs do not duplicate data. |
| `src/utils.py` | Splits the stream into batches, so inserts are sent via `execute_values` instead of one query per row. |
| `main.py` | Wires the steps together: config → client → parser → batching → storage. |

## Data model

Table `github_repositories`, key `id`:

| Column | Type | Meaning |
| :--- | :--- | :--- |
| `id` | `BIGINT PRIMARY KEY` | GitHub repository id |
| `full_name` | `TEXT NOT NULL` | `owner/name` |
| `stars` | `INTEGER NOT NULL` | stargazers count |
| `ingested_at` | `TIMESTAMPTZ` | when the row was first loaded |
| `updated_at` | `TIMESTAMPTZ` | last UPSERT touch |

## Configuration

Copy `.env.example` to `.env` and fill in:

| Variable | Purpose |
| :--- | :--- |
| `GITHUB_TOKEN` | personal access token for the GitHub API |
| `DATABASE_URL` | PostgreSQL connection string (Neon) |

`.env` is not committed (see `.gitignore`).

## Run

```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1       # Windows; Linux: source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
python main.py                     # ingest
pytest                             # 30 tests, no network, no real DB
ruff check .                       # linter
```

## Guarantees

- Re-running the pipeline does not duplicate rows: `ON CONFLICT (id) DO UPDATE`.
- Invalid records do not stop the run: they are written to `output/errors.jsonl`.
- Tests run offline: HTTP and `time.sleep` are mocked.