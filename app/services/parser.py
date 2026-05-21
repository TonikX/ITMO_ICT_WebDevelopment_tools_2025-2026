import asyncio
import os
from typing import Any, Optional

import httpx
from celery.result import AsyncResult
from fastapi import HTTPException
from kombu.exceptions import OperationalError

from celery_app.celery import celery_app
from celery_app.tasks import parse_url_task

parser_url = os.getenv("PARSER_URL", "http://parser:8001")


async def fetch_parsed_page(url: str) -> dict[str, Any]:
    endpoint = f"{parser_url.rstrip('/')}/parse"
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(endpoint, json={"url": url})
    except httpx.RequestError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    if response.status_code >= 400:
        detail: str | list | dict = response.text
        try:
            body = response.json()
            if isinstance(body, dict) and "detail" in body:
                detail = body["detail"]
        except ValueError:
            pass
        raise HTTPException(status_code=response.status_code, detail=detail)

    return response.json()


def enqueue_parse_task(url: str):
    try:
        return parse_url_task.delay(url)
    except OperationalError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


def _read_task_status(task_id: str) -> dict[str, Any]:
    task_result = AsyncResult(task_id, app=celery_app)
    state = task_result.state.lower()
    payload: dict[str, Any] = {"task_id": task_id, "state": state}

    if state == "success":
        payload["result"] = task_result.result
        return payload

    if state == "failure":
        payload["error"] = str(task_result.info) if task_result.info else "Task failed"
        return payload

    return payload


async def get_task_status(task_id: str) -> dict[str, Any]:
    return await asyncio.to_thread(_read_task_status, task_id)
