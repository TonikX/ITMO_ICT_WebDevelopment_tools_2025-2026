import asyncio

import aiohttp
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.celery_tasks import parse_url
from app.db.database import get_db
from app.deps import get_current_user
from app.models.models import Task, TaskTag, TimeEntry, User
from app.schemas import ParseRequest, TaskCreate, TaskPublic, TaskUpdate, TimeAdd

router = APIRouter()


async def _call_parser_http(url: str) -> str:
    timeout = aiohttp.ClientTimeout(total=30)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        async with session.post(
            "http://parser:8001/parse",
            json={"url": url},
        ) as response:
            response.raise_for_status()
            data = await response.json()
    title = data.get("title")
    if not isinstance(title, str):
        raise ValueError("Invalid parser response")
    return title


def _task_public_load():
    return (
        selectinload(Task.time_entries),
        selectinload(Task.tag_links).selectinload(TaskTag.tag),
    )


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

    task_id = task.id
    await db.commit()
    task = (
        await db.scalars(
            select(Task).where(Task.id == task_id).options(*_task_public_load()),
        )
    ).one()

    return task


@router.get("", response_model=list[TaskPublic])
async def list_tasks(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    stmt = select(Task).where(Task.user_id == user.id).options(*_task_public_load())
    tasks = (await db.scalars(stmt)).all()
    return tasks


@router.get("/{task_id}", response_model=TaskPublic)
async def get_task(
    task_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    stmt = (
        select(Task)
        .where(Task.id == task_id, Task.user_id == user.id)
        .options(*_task_public_load())
    )
    task = (await db.scalars(stmt)).first()

    if not task:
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
    task = (
        await db.scalars(
            select(Task).where(Task.id == task_id).options(*_task_public_load()),
        )
    ).one()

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

    task = (
        await db.scalars(
            select(Task).where(Task.id == task_id).options(*_task_public_load()),
        )
    ).one()
    return task


@router.post("/parse", response_model=TaskPublic)
async def parse_task(
    body: ParseRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    try:
        title = await _call_parser_http(body.url)
    except aiohttp.ClientError as e:
        raise HTTPException(status_code=502, detail=str(e)) from e
    except ValueError as e:
        raise HTTPException(status_code=502, detail=str(e)) from e

    task = Task(
        user_id=user.id,
        title=title,
        description=None,
        deadline=None,
        priority=None,
    )
    db.add(task)
    await db.commit()
    await db.refresh(task)
    task = (
        await db.scalars(
            select(Task).where(Task.id == task.id).options(*_task_public_load()),
        )
    ).one()

    return task


@router.post("/parse-async")
async def parse_task_async(
    body: ParseRequest,
    user: User = Depends(get_current_user),
):
    async_result = await asyncio.to_thread(
        parse_url.delay,
        url=body.url,
        user_id=user.id,
    )
    return {"task_id": async_result.id}
