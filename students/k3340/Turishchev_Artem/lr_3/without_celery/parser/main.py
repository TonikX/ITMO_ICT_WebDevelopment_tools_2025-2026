import os

from fastapi import FastAPI, HTTPException

from async_parser import run_async_parsing
from models import ParseRunResponse, ParseUrlsRequest
from multiprocessing_parser import run_multiprocessing_parsing
from parser_utils import ensure_parsed_pages_table
from threading_parser import run_threading_parsing


app = FastAPI(title="LR3 Parser Service")

PARSER_MODE = os.getenv("PARSER_MODE", "threading")


@app.on_event("startup")
def on_startup() -> None:
    ensure_parsed_pages_table()


def _validate_urls(urls: list[str]) -> None:
    if not urls:
        raise HTTPException(status_code=400, detail="URL list must not be empty")


@app.get("/")
def hello() -> dict:
    return {"message": "LR3 parser service", "parser_mode": PARSER_MODE}


@app.post("/parse", response_model=ParseRunResponse)
async def parse(data: ParseUrlsRequest) -> dict:
    _validate_urls(data.urls)

    if PARSER_MODE == "threading":
        return run_threading_parsing(data.urls)
    if PARSER_MODE == "multiprocessing":
        return run_multiprocessing_parsing(data.urls)
    if PARSER_MODE == "async":
        return await run_async_parsing(data.urls)

    raise HTTPException(status_code=500, detail=f"Unknown parser mode: {PARSER_MODE}")
