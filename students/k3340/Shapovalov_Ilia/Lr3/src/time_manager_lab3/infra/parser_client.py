import httpx

from time_manager_lab3.domain.models import ParsedPage
from time_manager_lab3.infra.config import settings


class ParserClient:
    def __init__(self, base_url: str = settings.parser_service_url) -> None:
        self.base_url = base_url.rstrip("/")

    def parse(self, url: str) -> ParsedPage:
        response = httpx.post(f"{self.base_url}/parse", json={"url": url}, timeout=15.0)
        response.raise_for_status()
        payload = response.json()
        return ParsedPage(
            url=str(payload["url"]),
            title=payload.get("title"),
            source=str(payload["source"]),
            status=str(payload["status"]),
            error=payload.get("error"),
        )
