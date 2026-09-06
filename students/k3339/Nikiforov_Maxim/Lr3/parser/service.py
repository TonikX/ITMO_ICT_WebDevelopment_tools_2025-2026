from dataclasses import asdict, dataclass
import ipaddress
import os
import socket
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup
import psycopg
import requests

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://finance:finance@db:5432/finance")


@dataclass(slots=True)
class ParsedResult:
    url: str
    title: str
    approach: str

    def to_dict(self) -> dict[str, str]:
        return asdict(self)


def reject_private_destination(url: str) -> None:
    """Basic SSRF guard for a public-URL parser exposed through HTTP."""
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("Only absolute HTTP(S) URLs are allowed")
    default_port = 443 if parsed.scheme == "https" else 80
    for info in socket.getaddrinfo(parsed.hostname, parsed.port or default_port, type=socket.SOCK_STREAM):
        address = ipaddress.ip_address(info[4][0])
        if address.is_private or address.is_loopback or address.is_link_local or address.is_reserved:
            raise ValueError("Private and local network addresses are forbidden")


def fetch_public_url(url: str) -> requests.Response:
    current_url = url
    for _ in range(6):
        reject_private_destination(current_url)
        response = requests.get(
            current_url,
            timeout=(5, 20),
            headers={"User-Agent": "finance-parser-service/1.0"},
            allow_redirects=False,
        )
        if response.is_redirect or response.is_permanent_redirect:
            location = response.headers.get("location")
            response.close()
            if not location:
                raise ValueError("Redirect has no Location header")
            current_url = urljoin(current_url, location)
            continue
        response.raise_for_status()
        return response
    raise ValueError("Too many redirects")


def parse_and_save(url: str, approach: str) -> ParsedResult:
    response = fetch_public_url(url)
    if len(response.content) > 2_000_000:
        raise ValueError("Page is larger than 2 MB")
    document = BeautifulSoup(response.content, "html.parser")
    title = document.title.get_text(" ", strip=True) if document.title else "(без заголовка)"
    result = ParsedResult(url=response.url, title=title, approach=approach)
    with psycopg.connect(DATABASE_URL) as connection:
        connection.execute(
            "INSERT INTO parsed_pages (url, title, approach) VALUES (%s, %s, %s)",
            (result.url, result.title, result.approach),
        )
    return result
