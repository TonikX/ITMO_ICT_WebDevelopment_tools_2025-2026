from __future__ import annotations

import argparse
import os
import sys
import time
from dataclasses import dataclass
from html.parser import HTMLParser
from ipaddress import ip_address
from pathlib import Path
from typing import Literal
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, UniqueConstraint, create_engine, event, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Mapped, Session, mapped_column, sessionmaker
from sqlalchemy.pool import StaticPool

BASE_DIR = Path(__file__).resolve().parent
LR1_DIR = BASE_DIR.parent.parent / "Lr1"
if str(LR1_DIR) not in sys.path:
    sys.path.insert(0, str(LR1_DIR))

from app.db.base import Base  # noqa: E402
from app.models.user import User  # noqa: E402

Approach = Literal["threading", "multiprocessing", "asyncio", "http-service"]
DEFAULT_TIMEOUT = 10
PARSER_USER_EMAIL = "lr2-parser@example.local"
BLOCKED_HOSTS = {"localhost", "api", "parser", "postgres", "redis"}
DATABASE_URL = os.environ.get("LR2_DATABASE_URL") or os.environ.get(
    "DATABASE_URL",
    f"sqlite+pysqlite:///{BASE_DIR / 'lr2_parsed_pages.sqlite3'}",
)
DEFAULT_URLS = [
    (BASE_DIR / "sample_pages" / "bank_deposits.html").as_uri(),
    (BASE_DIR / "sample_pages" / "currency_rates.html").as_uri(),
    (BASE_DIR / "sample_pages" / "subscription_prices.html").as_uri(),
]
EXTERNAL_URLS = [
    "https://www.investing.com/",
    "https://www.bankofengland.co.uk/statistics",
    "https://data.worldbank.org/",
]


class ParseError(RuntimeError):
    pass


class ParsedPage(Base):
    __tablename__ = "parsed_pages"
    __table_args__ = (UniqueConstraint("url", "approach", name="uq_parsed_pages_url_approach"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    url: Mapped[str] = mapped_column(Text, nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    approach: Mapped[str] = mapped_column(String(32), nullable=False)
    host: Mapped[str | None] = mapped_column(String(255), nullable=True)
    parsed_at: Mapped[object] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class TitleParser(HTMLParser):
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
    def title(self) -> str | None:
        title = " ".join(part.strip() for part in self._parts if part.strip())
        return " ".join(title.split()) or None


@dataclass(frozen=True)
class ParseResult:
    url: str
    title: str
    approach: str
    page_id: int


def _engine_kwargs() -> dict:
    kwargs: dict = {"pool_pre_ping": True}
    if DATABASE_URL.startswith("sqlite"):
        kwargs["connect_args"] = {"check_same_thread": False}
    if DATABASE_URL.startswith("sqlite") and ":memory:" in DATABASE_URL:
        kwargs["poolclass"] = StaticPool
    return kwargs


engine = create_engine(DATABASE_URL, **_engine_kwargs())
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


@event.listens_for(engine, "connect")
def enable_sqlite_foreign_keys(dbapi_connection, connection_record) -> None:
    if DATABASE_URL.startswith("sqlite"):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


def init_database() -> None:
    Base.metadata.create_all(bind=engine, tables=[User.__table__, ParsedPage.__table__])
    with SessionLocal() as session:
        get_or_create_parser_user(session)


def get_or_create_parser_user(session: Session) -> User:
    user = session.scalar(select(User).where(User.email == PARSER_USER_EMAIL))
    if user is not None:
        return user

    user = User(
        email=PARSER_USER_EMAIL,
        full_name="LR2 Parser",
        hashed_password="not-used-for-lr2",
        is_active=True,
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def extract_title(html: str) -> str:
    parser = TitleParser()
    parser.feed(html)
    if parser.title is None:
        raise ParseError("HTML page does not contain a <title> tag")
    return parser.title


def fetch_html(url: str, timeout: int = DEFAULT_TIMEOUT) -> str:
    parsed = urlparse(url)
    if parsed.scheme == "file":
        path = Path(parsed.path)
        return path.read_text(encoding="utf-8")
    ensure_public_http_url(url)

    request = Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; ITMO-LR2-Parser/1.0)",
            "Accept": "text/html,application/xhtml+xml",
        },
    )

    try:
        with urlopen(request, timeout=timeout) as response:
            charset = response.headers.get_content_charset() or "utf-8"
            body = response.read()
    except HTTPError as error:
        raise ParseError(f"HTTP error {error.code} for {url}") from error
    except URLError as error:
        raise ParseError(f"Network error for {url}: {error.reason}") from error
    except TimeoutError as error:
        raise ParseError(f"Timeout while loading {url}") from error

    return body.decode(charset, errors="replace")


def ensure_public_http_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise ParseError("Only http and https URLs can be parsed")

    host = (parsed.hostname or "").rstrip(".").lower()
    if not host:
        raise ParseError("URL must contain a host")
    if host in BLOCKED_HOSTS or host.endswith(".local") or "." not in host:
        raise ParseError("Local and internal hosts are not allowed")

    try:
        address = ip_address(host)
    except ValueError:
        return

    if (
        address.is_loopback
        or address.is_private
        or address.is_link_local
        or address.is_reserved
        or address.is_multicast
        or address.is_unspecified
    ):
        raise ParseError("Local and internal hosts are not allowed")


def save_page_title(url: str, title: str, approach: Approach) -> int:
    host = urlparse(url).netloc or None

    with SessionLocal() as session:
        owner = get_or_create_parser_user(session)
        page = session.scalar(select(ParsedPage).where(ParsedPage.url == url, ParsedPage.approach == approach))

        if page is None:
            page = ParsedPage(owner_id=owner.id, url=url, title=title, approach=approach, host=host)
            session.add(page)
        else:
            page.title = title
            page.host = host

        try:
            session.commit()
        except IntegrityError:
            session.rollback()
            page = session.scalar(select(ParsedPage).where(ParsedPage.url == url, ParsedPage.approach == approach))
            if page is None:
                raise
            page.title = title
            page.host = host
            session.commit()

        session.refresh(page)
        return page.id


def parse_and_save(url: str, approach: Approach) -> ParseResult:
    html = fetch_html(url)
    title = extract_title(html)
    page_id = save_page_title(url, title, approach)
    result = ParseResult(url=url, title=title, approach=approach, page_id=page_id)
    print(f"[{approach}] saved page_id={page_id} title={title!r} url={url}")
    return result


def chunked(items: list[str], workers: int) -> list[list[str]]:
    if not items:
        return []
    if workers < 1:
        raise ValueError("workers must be a positive integer")

    worker_count = min(workers, len(items))
    chunk_size, remainder = divmod(len(items), worker_count)
    chunks: list[list[str]] = []
    cursor = 0

    for index in range(worker_count):
        current_size = chunk_size + (1 if index < remainder else 0)
        chunks.append(items[cursor : cursor + current_size])
        cursor += current_size

    return chunks


def parse_urls(value: str | None, source: str = "local") -> list[str]:
    if not value:
        return EXTERNAL_URLS if source == "external" else DEFAULT_URLS

    urls = [item.strip() for item in value.split(",") if item.strip()]
    if not urls:
        raise ValueError("URL list must contain at least one URL")
    return urls


def build_parser(description: str) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--url-source", choices=["local", "external"], default="local")
    parser.add_argument("--urls", type=str, default=None, help="Comma-separated URL list")
    return parser


def print_summary(approach: str, url_count: int, workers: int, saved_count: int, error_count: int, elapsed: float) -> None:
    print(f"approach={approach}")
    print(f"urls={url_count}")
    print(f"workers={workers}")
    print(f"saved={saved_count}")
    print(f"errors={error_count}")
    print(f"elapsed_seconds={elapsed:.6f}")


def now() -> float:
    return time.perf_counter()
