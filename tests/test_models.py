import pytest
from pydantic import ValidationError

from src.models import Repository


@pytest.fixture
def sample_valid_repository() -> dict:
    return {
        "id": 1,
        "full_name": "name/surname",
        "html_url": "https://github.com/octocat/hello-world",
        "description": "sample_description",
        "stars": 2,
        "owner_login": "login/sample",
        "license_name": "sample_license_name",
        "updated_at": None,
    }


def test_valid_dict_parsing_and_stargazers_count_succcessfuly(
    sample_valid_repository: dict,
) -> None:
    sample_valid_repository["extra_field"] = "extra_value"
    sample_valid_repository.pop("stars")
    sample_valid_repository["stargazers_count"] = 4
    valid_repo = Repository.model_validate(sample_valid_repository)
    assert hasattr(valid_repo, "id")
    assert hasattr(valid_repo, "full_name")
    assert hasattr(valid_repo, "html_url")
    assert hasattr(valid_repo, "description")
    assert valid_repo.stars == 4
    assert hasattr(valid_repo, "owner_login")
    assert hasattr(valid_repo, "license_name")
    assert hasattr(valid_repo, "updated_at")
    assert not hasattr(valid_repo, "extra_field")


def test_strip_mandatory_fields(sample_valid_repository: dict) -> None:
    sample_valid_repository["full_name"] = "  strip/fullname  "
    sample_valid_repository["owner_login"] = "  striplogin  "
    valid_repo = Repository.model_validate(sample_valid_repository)
    assert valid_repo.full_name == "strip/fullname"
    assert valid_repo.owner_login == "striplogin"


def test_optional_fields_become_none(sample_valid_repository: dict) -> None:
    sample_valid_repository["description"] = ""
    sample_valid_repository["license_name"] = ""
    valid_repo = Repository.model_validate(sample_valid_repository)
    assert valid_repo.description is None
    assert valid_repo.license_name is None


@pytest.mark.parametrize(
    "field, invalid_value",
    [
        ("id", 0),
        ("full_name", " "),
        ("full_name", ""),
        ("full_name", "no_slash"),
        ("html_url", "noturl"),
        ("description", 5),
        ("updated_at", "not_datetime"),
        ("owner_login", ""),
        ("stars", -5),
        ("license_name", 4),
    ],
)
def test_mandatory_fields_validation_error(
    sample_valid_repository: dict, field: str, invalid_value: object
):

    sample_valid_repository[field] = invalid_value
    with pytest.raises(ValidationError):
        Repository.model_validate(sample_valid_repository)
