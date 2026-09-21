import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List

from app.api.assignments import router as assignments_router
from app.api.auth import router as auth_router
from app.api.tags import router as tags_router
from app.api.task_tags import router as task_tags_router
from app.api.tasks import router as tasks_router
from app.api.users import router as users_router

app = FastAPI(title="Time Manager")

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(tasks_router)
app.include_router(tags_router)
app.include_router(assignments_router)
app.include_router(task_tags_router)

# Модели для парсинга
class ParseRequest(BaseModel):
    url: str
    user_id: Optional[int] = 3

class BatchParseRequest(BaseModel):
    urls: List[str]
    user_id: Optional[int] = 3

@app.get("/")
async def root():
    return {"message": "Hello World"}

# Подзадача 2: Прямой вызов парсера через HTTP
@app.post("/api/parse-direct")
async def parse_direct(request: ParseRequest):
    """
    Вызов парсера напрямую через HTTP (без очереди)
    """
    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                "http://parser_service:8001/parse",
                json={"url": request.url, "user_id": request.user_id}
            )
            return response.json()
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Parser service timeout")
    except httpx.ConnectError:
        raise HTTPException(status_code=503, detail="Parser service is not available")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Parser service error: {str(e)}")

# Подзадача 3: Вызов парсера через очередь
@app.post("/api/parse-queue")
async def parse_via_queue(request: ParseRequest):
    """
    Вызов парсера через очередь - FastAPI только запрашивает,
    парсер сам ставит задачу в Celery
    """
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                "http://parser_service:8001/parse-queue",
                json={"url": request.url, "user_id": request.user_id}
            )
            return response.json()
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Parser service timeout")
    except httpx.ConnectError:
        raise HTTPException(status_code=503, detail="Parser service is not available")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Parser service error: {str(e)}")

# Эндпоинт для проверки статуса задачи
@app.get("/api/task-status/{task_id}")
async def get_task_status(task_id: str):
    """
    Проверка статуса задачи в очереди через парсер сервис
    """
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"http://parser_service:8001/task-status/{task_id}"
            )
            return response.json()
    except httpx.ConnectError:
        raise HTTPException(status_code=503, detail="Parser service is not available")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))