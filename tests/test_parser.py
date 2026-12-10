import json
from pathlib import Path

import pytest

from src.parser import parse_repositories


@pytest.fixture
def sample_valid_repository() -> dict:
    return {
        "items": [
            {
                "id": 1,
                "full_name": "name/surname",
                "html_url": "https://github.com/octocat/hello-world",
                "description": "sample_description",
                "stargazers_count": 2,
                "owner": {"login": "octocat"},
                "license": {"name": "MIT"},
                "updated_at": None,
            }
        ]
    }


@pytest.fixture
def sample_valid_raw_page(sample_valid_repository) -> str:
    return json.dumps(sample_valid_repository)


@pytest.fixture
def sample_dlq_path(tmp_path: Path) -> Path:
    dlq_path = tmp_path / "errors.jsonl"
    return dlq_path


@pytest.fixture
def sample_valid_invalid_raw_page_mix(sample_valid_repository: dict) -> str:
    invalid_repository = {
        "id": 0,
        "full_name": "name/surname",
        "html_url": "https://github.com/octocat/hello-world",
        "description": "sample_description",
        "stargazers_count": 2,
        "owner": {"login": "octocat"},
        "license": {"name": "MIT"},
        "updated_at": None,
    }
    return json.dumps(
        {"items": [sample_valid_repository["items"][0], invalid_repository, "not_dict"]}
    )


def test_valid_raw_page_parsing(
    sample_valid_raw_page: dict, sample_dlq_path: Path
) -> None:
    clean_data = parse_repositories(sample_valid_raw_page, sample_dlq_path)
    repo = clean_data[0]
    assert repo.owner_login == "octocat"
    assert len(clean_data) == 1
    assert not sample_dlq_path.exists()


def test_both_valid_invalid_raw_page_parsing(
    sample_valid_invalid_raw_page_mix: dict, sample_dlq_path: Path
) -> None:
    clean_data = parse_repositories(sample_valid_invalid_raw_page_mix, sample_dlq_path)
    repo = clean_data[0]
    assert repo.owner_login == "octocat"
    assert len(clean_data) == 1
    assert sample_dlq_path.exists()
    lines = sample_dlq_path.read_text(encoding="utf-8").splitlines()
    for line in lines:
        record = json.loads(line)
        assert "raw" in record
        assert "errors" in record
    assert len(lines) == 2


@pytest.mark.parametrize(
    "raw_page",
    [
        "[1, 2, 3]",
        "{}",
        '["items missing"]',
    ],
)
def test_expected_value_errors(raw_page):
    with pytest.raises(ValueError, match="Expected"):
        parse_repositories(raw_page)


def test_payload_is_not_json() -> None:
    invalid_payload = "{not json"
    with pytest.raises(json.JSONDecodeError):
        parse_repositories(invalid_payload)
