import os

os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
os.environ.setdefault("REDIS_URL", "memory://")
os.environ.setdefault("PARSER_SERVICE_URL", "http://parser")

from time_manager_lab3.application.parser import extract_title
from time_manager_lab3.domain.models import ParsedPage
from time_manager_lab3.infra.persistence.database import SessionFactory, create_schema, drop_schema
from time_manager_lab3.infra.persistence.repository import ParsedPageRepository


def test_extract_title() -> None:
    html = "<html><head><title>Example Domain</title></head><body></body></html>"
    assert extract_title(html) == "Example Domain"


def test_repository_saves_page() -> None:
    drop_schema()
    create_schema()
    page = ParsedPage(url="https://example.com", title="Example", source="tests", status="ok")
    with SessionFactory() as session:
        repository = ParsedPageRepository(session)
        repository.save(page)
        saved = repository.list_recent()[0]
    assert saved.url == "https://example.com"
    assert saved.title == "Example"
