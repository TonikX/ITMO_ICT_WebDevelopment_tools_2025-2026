import os
from typing import List

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel


class ParseUrlsRequest(BaseModel):
    urls: List[str]


class ParsedPageRead(BaseModel):
    id: int | None = None
    url: str
    title: str | None = None
    parser_type: str
    parsed_at: str | None = None
    error: str | None = None


class ParseRunResponse(BaseModel):
    parser_type: str
    elapsed_seconds: float
    results: List[ParsedPageRead]


app = FastAPI(title="LR3 Parser Gateway API")

PARSER_URLS = {
    "threading": os.getenv("THREADING_PARSER_URL", "http://threading-parser:8001/parse"),
    "multiprocessing": os.getenv("MULTIPROCESSING_PARSER_URL", "http://multiprocessing-parser:8001/parse"),
    "async": os.getenv("ASYNC_PARSER_URL", "http://async-parser:8001/parse"),
}


def _validate_urls(urls: List[str]) -> None:
    if not urls:
        raise HTTPException(status_code=400, detail="URL list must not be empty")


async def _call_parser(parser_type: str, urls: List[str]) -> dict:
    _validate_urls(urls)
    parser_url = PARSER_URLS[parser_type]

    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(parser_url, json={"urls": urls})
            response.raise_for_status()
            return response.json()
    except httpx.HTTPStatusError as exc:
        raise HTTPException(
            status_code=exc.response.status_code,
            detail=exc.response.text,
        ) from exc
    except httpx.RequestError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Parser service is unavailable: {exc}",
        ) from exc


@app.get("/")
def hello() -> dict:
    return {"message": "LR3 API. Use /parsing/threading, /parsing/multiprocessing or /parsing/async"}


@app.post("/parsing/threading", response_model=ParseRunResponse)
async def parse_with_threading(data: ParseUrlsRequest) -> dict:
    return await _call_parser("threading", data.urls)


@app.post("/parsing/multiprocessing", response_model=ParseRunResponse)
async def parse_with_multiprocessing(data: ParseUrlsRequest) -> dict:
    return await _call_parser("multiprocessing", data.urls)


@app.post("/parsing/async", response_model=ParseRunResponse)
async def parse_with_async(data: ParseUrlsRequest) -> dict:
    return await _call_parser("async", data.urls)
