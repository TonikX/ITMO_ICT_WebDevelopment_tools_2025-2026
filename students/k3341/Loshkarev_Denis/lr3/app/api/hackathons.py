from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload # Для загрузки вложенных объектов
from app.db import get_async_session
from app.models.hackathons import (
    Hackathon, HackathonCreate, HackathonRead, HackathonReadWithTasks,
    Task, TaskCreate, TaskRead
)

router = APIRouter(prefix="/hackathons", tags=["Hackathons"])


@router.post("/", response_model=HackathonRead)
async def create_hackathon(data: HackathonCreate, session: AsyncSession = Depends(get_async_session)):
    new_h = Hackathon.model_validate(data)
    session.add(new_h)
    await session.commit()
    await session.refresh(new_h)
    return new_h

@router.get("/", response_model=list[HackathonRead])
async def list_hackathons(session: AsyncSession = Depends(get_async_session)):
    result = await session.execute(select(Hackathon))
    return result.scalars().all()

@router.get("/{hackathon_id}", response_model=HackathonReadWithTasks)
async def get_hackathon(hackathon_id: int, session: AsyncSession = Depends(get_async_session)):
    result = await session.execute(
        select(Hackathon).where(Hackathon.id == hackathon_id).options(selectinload(Hackathon.tasks))
    )
    hackathon = result.scalar_one_or_none()
    if not hackathon:
        raise HTTPException(status_code=404, detail="Hackathon not found")
    return hackathon


@router.post("/tasks", response_model=TaskRead)
async def create_task(data: TaskCreate, session: AsyncSession = Depends(get_async_session)):
    new_task = Task.model_validate(data)
    session.add(new_task)
    await session.commit()
    await session.refresh(new_task)
    return new_task