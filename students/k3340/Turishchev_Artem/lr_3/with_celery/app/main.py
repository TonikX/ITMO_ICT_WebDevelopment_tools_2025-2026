from typing import List

import httpx
from celery.result import AsyncResult
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from celery_app import celery_app
from parser_client import get_parser_url
from tasks import parse_urls_task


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


class CeleryTaskCreatedResponse(BaseModel):
    task_id: str
    status: str
    parser_type: str
    message: str


class CeleryTaskStatusResponse(BaseModel):
    task_id: str
    status: str
    result: dict | None = None
    error: str | None = None


app = FastAPI(title="LR3 Parser Gateway API with Celery")


def _validate_urls(urls: List[str]) -> None:
    if not urls:
        raise HTTPException(status_code=400, detail="URL list must not be empty")


async def _call_parser(parser_type: str, urls: List[str]) -> dict:
    _validate_urls(urls)
    try:
        parser_url = get_parser_url(parser_type)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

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
    return {
        "message": "LR3 API. Direct endpoints and Celery queue endpoints are available",
        "direct": ["/parsing/threading", "/parsing/multiprocessing", "/parsing/async"],
        "celery": ["/parsing/celery/{parser_type}", "/parsing/tasks/{task_id}"],
    }


@app.post("/parsing/threading", response_model=ParseRunResponse)
async def parse_with_threading(data: ParseUrlsRequest) -> dict:
    return await _call_parser("threading", data.urls)


@app.post("/parsing/multiprocessing", response_model=ParseRunResponse)
async def parse_with_multiprocessing(data: ParseUrlsRequest) -> dict:
    return await _call_parser("multiprocessing", data.urls)


@app.post("/parsing/async", response_model=ParseRunResponse)
async def parse_with_async(data: ParseUrlsRequest) -> dict:
    return await _call_parser("async", data.urls)


@app.post("/parsing/celery/{parser_type}", response_model=CeleryTaskCreatedResponse)
def parse_with_celery(parser_type: str, data: ParseUrlsRequest) -> dict:
    _validate_urls(data.urls)
    try:
        get_parser_url(parser_type)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    task = parse_urls_task.delay(parser_type, data.urls)
    return {
        "task_id": task.id,
        "status": task.status,
        "parser_type": parser_type,
        "message": "Parsing task has been sent to Celery queue",
    }


@app.get("/parsing/tasks/{task_id}", response_model=CeleryTaskStatusResponse)
def get_parse_task_result(task_id: str) -> dict:
    task_result = AsyncResult(task_id, app=celery_app)

    response = {
        "task_id": task_id,
        "status": task_result.status,
        "result": None,
        "error": None,
    }

    if task_result.successful():
        response["result"] = task_result.result
    elif task_result.failed():
        response["error"] = str(task_result.result)

    return response
