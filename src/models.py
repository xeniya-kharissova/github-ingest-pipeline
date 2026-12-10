from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
    field_validator,
)


class Repository(BaseModel):
    model_config = ConfigDict(extra="ignore", populate_by_name=True)
    id: int = Field(gt=0)
    full_name: str = Field(min_length=1)
    html_url: HttpUrl
    description: str | None = None
    stars: int = Field(default=0, ge=0, alias="stargazers_count")
    owner_login: str = Field(min_length=1)
    license_name: str | None = None
    updated_at: datetime | None = None

    @field_validator("full_name", "owner_login", mode="before")
    @classmethod
    def full_name_owner_login_strip(cls, v: object) -> object:
        if isinstance(v, str):
            return v.strip()
        return v

    @field_validator("description", "license_name", mode="before")
    @classmethod
    def license_name_description_strip(cls, v: object) -> object:
        if isinstance(v, str):
            v = v.strip()
            if not v:
                return None
        return v

    @field_validator("full_name")
    @classmethod
    def validate_slash_char(cls, v: str) -> str:
        if "/" not in v:
            raise ValueError("Invalid format '/' must be in full_name")
        return v
