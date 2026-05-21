from __future__ import annotations

from html import unescape
from html.parser import HTMLParser


class TitleHTMLParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._inside_title = False
        self._parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() == "title":
            self._inside_title = True

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "title":
            self._inside_title = False

    def handle_data(self, data: str) -> None:
        if self._inside_title:
            self._parts.append(data)

    @property
    def title(self) -> str:
        return " ".join(part.strip() for part in self._parts if part.strip())


def extract_title(html: str, fallback: str = "Untitled page") -> str:
    parser = TitleHTMLParser()
    parser.feed(html)
    title = unescape(parser.title).strip()
    return " ".join(title.split()) or fallback

