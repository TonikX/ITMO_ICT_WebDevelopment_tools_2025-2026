import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from parser_service.parser import parse_url

app = FastAPI(title="Parser Service")


class ParseRequest(BaseModel):
    url: str


class ParseResponse(BaseModel):
    url: str
    title: str


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "Parser Service"}


@app.post("/parse", response_model=ParseResponse)
def parse(payload: ParseRequest) -> ParseResponse:
    try:
        title = parse_url(payload.url)
    except requests.RequestException as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    return ParseResponse(url=payload.url, title=title)
