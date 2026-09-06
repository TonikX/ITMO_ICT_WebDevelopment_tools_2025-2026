from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, HttpUrl
import requests

from parser.service import parse_and_save

app = FastAPI(title="Parser service", version="1.0.0")


class ParseRequest(BaseModel):
    url: HttpUrl


class ParseResponse(BaseModel):
    url: str
    title: str
    approach: str


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/parse", response_model=ParseResponse)
def parse(payload: ParseRequest) -> dict[str, str]:
    try:
        return parse_and_save(str(payload.url), "http-service").to_dict()
    except (requests.RequestException, ValueError, OSError) as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
