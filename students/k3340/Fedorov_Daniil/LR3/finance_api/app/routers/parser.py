# app/routers/parser.py

import os

import requests
from celery.result import AsyncResult
from dotenv import load_dotenv
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from celery_worker.celery_app import app as celery_app
from celery_worker.tasks import parse_url_task


load_dotenv()

router = APIRouter(prefix="/parser", tags=["Parser"])


PARSER_SERVICE_URL = os.getenv(
    "PARSER_SERVICE_URL",
    "http://127.0.0.1:8001"
)


class ParseRequest(BaseModel):
    url: str


@router.post("/parse")
def parse_url(request: ParseRequest):
    try:
        response = requests.post(
            f"{PARSER_SERVICE_URL}/parse",
            json={"url": request.url},
            timeout=15
        )

        response.raise_for_status()

        return {
            "message": "Парсер сработал",
            "parser_response": response.json()
        }

    except requests.RequestException as error:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка при вызове parser-service: {error}"
        )


@router.post("/parse-async")
def parse_url_async(request: ParseRequest):
    task = parse_url_task.delay(request.url)
    return {
        "message": "Парсинг добавлен в очередь",
        "task_id": task.id,
        "status": "PENDING"
    }


@router.get("/tasks/{task_id}")
def get_task_status(task_id: str):
    task_result = AsyncResult(task_id, app=celery_app)

    response = {
        "task_id": task_id,
        "status": task_result.status
    }

    if task_result.successful():
        response["result"] = task_result.result

    elif task_result.failed():
        response["error"] = str(task_result.result)

    return response