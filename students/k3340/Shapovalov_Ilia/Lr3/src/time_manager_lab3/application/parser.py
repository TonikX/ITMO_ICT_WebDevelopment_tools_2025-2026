from html.parser import HTMLParser

import httpx

from time_manager_lab3.domain.models import ParsedPage


class TitleParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._inside_title = False
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() == "title":
            self._inside_title = True

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "title":
            self._inside_title = False

    def handle_data(self, data: str) -> None:
        if self._inside_title:
            self.parts.append(data.strip())

    @property
    def title(self) -> str | None:
        value = " ".join(part for part in self.parts if part).strip()
        return value or None


def extract_title(html: str) -> str | None:
    parser = TitleParser()
    parser.feed(html)
    return parser.title


def parse_url(url: str, source: str) -> ParsedPage:
    try:
        response = httpx.get(url, timeout=10.0, follow_redirects=True)
        response.raise_for_status()
        return ParsedPage(url=url, title=extract_title(response.text), source=source, status="ok")
    except httpx.HTTPError as exc:
        return ParsedPage(url=url, title=None, source=source, status="error", error=str(exc))
