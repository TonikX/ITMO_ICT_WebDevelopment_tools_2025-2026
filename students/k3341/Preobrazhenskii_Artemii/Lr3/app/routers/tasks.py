from datetime import datetime

import requests
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.celery_tasks import parse_url
from app.db.database import get_db
from app.deps import get_current_user
from app.models.models import Task, TaskTag, TimeEntry, User
from app.schemas import ParseRequest, TaskCreate, TaskPublic, TaskUpdate, TimeAdd

router = APIRouter()


@router.post("", response_model=TaskPublic)
async def create_task(body: TaskCreate, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    task = Task(
        user_id=user.id,
        title=body.title,
        description=body.description,
        deadline=body.deadline,
        priority=body.priority,
    )
    db.add(task)
    await db.commit()
    await db.refresh(task)

    for tag_id in body.tag_ids:
        db.add(TaskTag(task_id=task.id, tag_id=tag_id))

    await db.commit()
    await db.refresh(task)

    return task


@router.get("", response_model=list[TaskPublic])
async def list_tasks(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    tasks = (await db.scalars(select(Task).where(Task.user_id == user.id))).all()
    return tasks


@router.get("/{task_id}", response_model=TaskPublic)
async def get_task(
    task_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    task = await db.get(Task, task_id)

    if not task or task.user_id != user.id:
        raise HTTPException(status_code=404, detail="Not found")

    return task


@router.put("/{task_id}", response_model=TaskPublic)
async def update_task(
    task_id: int,
    body: TaskUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    task = await db.get(Task, task_id)

    if not task or task.user_id != user.id:
        raise HTTPException(status_code=404, detail="Not found")

    data = body.model_dump(exclude_unset=True)

    for key, value in data.items():
        setattr(task, key, value)

    await db.commit()
    await db.refresh(task)

    return task


@router.delete("/{task_id}")
async def delete_task(
    task_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    task = await db.get(Task, task_id)

    if not task or task.user_id != user.id:
        raise HTTPException(status_code=404, detail="Not found")

    await db.delete(task)
    await db.commit()

    return {"ok": True}


@router.post("/{task_id}/time", response_model=TaskPublic)
async def add_time(
    task_id: int,
    body: TimeAdd,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    task = await db.get(Task, task_id)

    if not task or task.user_id != user.id:
        raise HTTPException(status_code=404, detail="Not found")

    db.add(TimeEntry(task_id=task.id, minutes=body.minutes))
    await db.commit()

    await db.refresh(task)
    return task


@router.post("/parse", response_model=TaskPublic)
async def parse_task(
    body: ParseRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    try:
        response = requests.post(
            "http://parser:8001/parse",
            json={"url": body.url},
            timeout=30,
        )
        response.raise_for_status()
    except requests.RequestException as e:
        raise HTTPException(status_code=502, detail=str(e))

    data = response.json()
    title = data.get("title")
    description = data.get("description")
    deadline = data.get("deadline")
    priority = data.get("priority")

    if not isinstance(title, str) or not isinstance(priority, int):
        raise HTTPException(status_code=502, detail="Invalid parser response")

    parsed_deadline = None
    if isinstance(deadline, str) and deadline:
        try:
            parsed_deadline = datetime.fromisoformat(deadline.replace("Z", "+00:00"))
        except ValueError:
            parsed_deadline = None

    task = Task(
        user_id=user.id,
        title=title[:255] or "Parsed task",
        description=description if isinstance(description, str) else None,
        deadline=parsed_deadline,
        priority=max(1, min(5, priority)),
    )
    db.add(task)
    await db.commit()
    await db.refresh(task)

    return task


@router.post("/parse-async")
async def parse_task_async(
    body: ParseRequest,
    user: User = Depends(get_current_user),
):
    task = parse_url.delay(url=body.url, user_id=user.id)
    return {"task_id": task.id}
