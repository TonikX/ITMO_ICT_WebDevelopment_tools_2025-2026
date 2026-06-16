from typing import Annotated

import requests
from bs4 import BeautifulSoup
from fastapi import Depends, FastAPI, HTTPException, status
from pydantic import BaseModel, HttpUrl
from sqlmodel import Session

from app.db.session import get_session, init_db
from app.models.parsed_page import ParsedPage

app = FastAPI(title="Parser Service", version="1.0.0")


class ParseRequest(BaseModel):
    url: HttpUrl


@app.on_event("startup")
def startup() -> None:
    init_db()


def extract_title(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    if soup.title and soup.title.string:
        return soup.title.string.strip()
    heading = soup.find("h1")
    if heading:
        return heading.get_text(strip=True)
    return "Untitled page"


@app.post("/parse", response_model=ParsedPage)
def parse(payload: ParseRequest, session: Annotated[Session, Depends(get_session)]) -> ParsedPage:
    try:
        response = requests.get(str(payload.url), headers={"User-Agent": "BookcrossingParser/1.0"}, timeout=20)
        response.raise_for_status()
    except requests.RequestException as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc
    page = ParsedPage(url=str(payload.url), title=extract_title(response.text))
    session.add(page)
    session.commit()
    session.refresh(page)
    print(f"{page.url}: {page.title}")
    return page
