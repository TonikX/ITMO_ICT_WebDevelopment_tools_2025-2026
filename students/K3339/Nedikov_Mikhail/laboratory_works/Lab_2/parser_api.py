import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
from celery.result import AsyncResult

from celery_app import celery_app, parse_url_task, parse_batch_task
from sqlalchemy.ext.asyncio import create_async_engine

from task_2.parser_main import _parse_and_save_async

load_dotenv()

DB_URL = os.getenv("DB_URL")


class ParseRequest(BaseModel):
    url: str
    user_id: int = 3


class ParseResponse(BaseModel):
    status: str
    message: str
    url: str


class QueueResponse(BaseModel):
    task_id: str
    status: str
    message: str
    check_status_url: str


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Parser API started")
    yield
    print("Parser API shut down")


app = FastAPI(title="Parser Service", lifespan=lifespan)


# Подзадача 2: Синхронный парсинг
@app.post("/parse", response_model=ParseResponse)
async def parse_url(request: ParseRequest):
    """
    Синхронный парсинг - ждет завершения
    """
    try:
        engine = create_async_engine(DB_URL)
        try:
            await _parse_and_save_async(request.url, request.user_id, engine)
        finally:
            await engine.dispose()

        return ParseResponse(
            status="success",
            message=f"Successfully parsed {request.url}",
            url=request.url
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Подзадача 3: Асинхронный парсинг через очередь
@app.post("/parse-queue", response_model=QueueResponse)
async def parse_url_queue(request: ParseRequest):
    """
    Парсинг через очередь - возвращает task_id сразу
    """
    try:
        # Ставим задачу в Celery
        task = parse_url_task.delay(request.url, request.user_id)

        return QueueResponse(
            task_id=task.id,
            status="queued",
            message=f"Task {task.id} has been queued for parsing {request.url}",
            check_status_url=f"/task-status/{task.id}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to queue task: {str(e)}"
        )


# Эндпоинт для массового парсинга через очередь
@app.post("/parse-batch-queue")
async def parse_batch_queue(urls: list[str], user_id: int = 3):
    """
    Массовый парсинг через очередь
    """
    try:
        task = parse_batch_task.delay(urls, user_id)

        return {
            "task_id": task.id,
            "status": "queued",
            "total_urls": len(urls),
            "check_status_url": f"/task-status/{task.id}"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Эндпоинт для проверки статуса задачи
@app.get("/task-status/{task_id}")
async def get_task_status(task_id: str):
    """
    Проверка статуса задачи в Celery
    """
    try:
        task = AsyncResult(task_id, app=celery_app)

        response = {
            "task_id": task_id,
            "status": task.status,
        }

        if task.status == 'PENDING':
            response["message"] = "Task is waiting to be processed"
        elif task.status == 'PROGRESS':
            response["progress"] = task.info
        elif task.status == 'SUCCESS':
            response["result"] = task.result
        elif task.status == 'FAILURE':
            response["error"] = str(task.info)

        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8001)