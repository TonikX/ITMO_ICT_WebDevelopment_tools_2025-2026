from html.parser import HTMLParser
from typing import Iterable, List

from sqlmodel import Session, SQLModel

from database import engine
from models import ParsedPage


class TitleParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._inside_title = False
        self._parts: List[str] = []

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
        title = " ".join(part.strip() for part in self._parts if part.strip())
        return title or "Untitled page"


def extract_title(html: str) -> str:
    parser = TitleParser()
    parser.feed(html)
    return parser.title


def chunk_urls(urls: Iterable[str], chunks_count: int | None = None) -> list[list[str]]:
    url_list = list(urls)
    if not url_list:
        return []

    chunks_count = chunks_count or len(url_list)
    chunks_count = max(1, min(chunks_count, len(url_list)))
    chunk_size = (len(url_list) + chunks_count - 1) // chunks_count
    return [url_list[index : index + chunk_size] for index in range(0, len(url_list), chunk_size)]


def ensure_parsed_pages_table() -> None:
    SQLModel.metadata.create_all(engine, tables=[ParsedPage.__table__])


def save_parsed_page(url: str, title: str, parser_type: str) -> dict:
    with Session(engine) as session:
        parsed_page = ParsedPage(url=url, title=title, parser_type=parser_type)
        session.add(parsed_page)
        session.commit()
        session.refresh(parsed_page)
        return parsed_page.model_dump()
