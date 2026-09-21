import httpx

from app.core.config import settings
from app.schemas.parser import ParseRequest


class ParserServiceError(RuntimeError):
    def __init__(self, status_code: int, detail: str) -> None:
        self.status_code = status_code
        self.detail = detail
        super().__init__(detail)


def call_parser_service(payload: ParseRequest) -> dict:
    try:
        response = httpx.post(
            f"{settings.parser_service_url.rstrip('/')}/parse",
            json={"url": str(payload.url)},
            timeout=20,
        )
    except httpx.RequestError as error:
        raise ParserServiceError(502, f"Parser service is unavailable: {error}") from error

    if response.status_code >= 400:
        if response.status_code >= 500:
            raise ParserServiceError(response.status_code, "Parser service failed to process the URL")

        detail: str
        try:
            data = response.json()
            detail = str(data.get("detail", response.text))
        except ValueError:
            detail = response.text
        raise ParserServiceError(response.status_code, detail)

    return response.json()
