from fastapi import APIRouter, HTTPException
import httpx
from app.tasks import run_parsing_task 

router = APIRouter(prefix="/parser", tags=["Parser"])

@router.post("/sync")
async def parse_sync(url: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(f"http://parser:8000/parse?url={url}")
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail=response.text)
        return response.json()

@router.post("/async")
async def parse_async(url: str):
    """Вызов через очередь"""
    task = await run_parsing_task.kiq(url)
    return {"task_id": task.task_id, "status": "Task sent to worker"}