from fastapi import FastAPI

from time_manager_lab3.application.parser import parse_url
from time_manager_lab3.infra.persistence.database import SessionFactory, create_schema
from time_manager_lab3.infra.persistence.repository import ParsedPageRepository
from time_manager_lab3.presentation.schemas import ParsedPageResponse, ParseRequest

app = FastAPI(title="Time Manager Parser Service", version="0.1.0")


@app.on_event("startup")
def on_startup() -> None:
    create_schema()


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/parse", response_model=ParsedPageResponse, tags=["parser"])
def parse(request: ParseRequest) -> ParsedPageResponse:
    page = parse_url(str(request.url), source="parser-http")
    with SessionFactory() as session:
        ParsedPageRepository(session).save(page)
    return ParsedPageResponse(**page.__dict__)
