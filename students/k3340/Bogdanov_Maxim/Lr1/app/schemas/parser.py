from ipaddress import ip_address

from pydantic import BaseModel, ConfigDict, Field, HttpUrl
from pydantic.functional_validators import field_validator

BLOCKED_HOSTS = {"localhost", "api", "parser", "postgres", "redis"}


def validate_public_http_url(value: HttpUrl) -> HttpUrl:
    host = (value.host or "").rstrip(".").lower()
    if not host:
        raise ValueError("URL must contain a host")
    if host in BLOCKED_HOSTS or host.endswith(".local") or "." not in host:
        raise ValueError("Local and internal hosts are not allowed")

    try:
        address = ip_address(host)
    except ValueError:
        return value

    if (
        address.is_loopback
        or address.is_private
        or address.is_link_local
        or address.is_reserved
        or address.is_multicast
        or address.is_unspecified
    ):
        raise ValueError("Local and internal hosts are not allowed")

    return value


class ParseRequest(BaseModel):
    url: HttpUrl

    @field_validator("url")
    @classmethod
    def url_must_be_public(cls, value: HttpUrl) -> HttpUrl:
        return validate_public_http_url(value)


class ParseResponse(BaseModel):
    url: str
    title: str
    approach: str
    page_id: int


class ParseTaskCreated(BaseModel):
    task_id: str
    status: str


class ParseTaskStatus(BaseModel):
    task_id: str
    status: str
    result: ParseResponse | None = None
    error: str | None = None


class ParserError(BaseModel):
    model_config = ConfigDict(extra="forbid")

    detail: str = Field(min_length=1)
