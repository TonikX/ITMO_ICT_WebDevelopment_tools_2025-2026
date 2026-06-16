import httpx

from app.core.config import get_settings


def parse_url_through_service(url: str) -> dict[str, object]:
    settings = get_settings()
    response = httpx.post(f"{settings.parser_service_url}/parse", json={"url": url}, timeout=30)
    response.raise_for_status()
    return response.json()
