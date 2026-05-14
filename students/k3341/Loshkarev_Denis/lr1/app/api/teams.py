from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.db import get_async_session
from app.models.teams import Team, TeamCreate, TeamRead, TeamUserLink
from app.models.users import User
from app.models.hackathons import Submission, SubmissionCreate, SubmissionRead
from app.api.auth import get_current_user

router = APIRouter(prefix="/teams", tags=["Teams"])

@router.post("/", response_model=TeamRead)
async def create_team(data: TeamCreate, session: AsyncSession = Depends(get_async_session)):
    team = Team.model_validate(data)
    session.add(team)
    await session.commit()
    await session.refresh(team)
    return team

@router.post("/join")
async def join_team(team_id: int, user_id: int, role: str = "developer", session: AsyncSession = Depends(get_async_session)):
    """Добавление участника в команду (Many-to-Many с доп. полем)"""
    link = TeamUserLink(team_id=team_id, user_id=user_id, role_in_team=role)
    session.add(link)
    await session.commit()
    return {"status": "User added to team", "role": role}

@router.post("/submit", response_model=SubmissionRead)
async def submit_project(
    data: SubmissionCreate, 
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(get_current_user)):
    """Загрузка работы"""
    submission = Submission.model_validate(data)
    session.add(submission)
    await session.commit()
    await session.refresh(submission)
    return submission

@router.get("/{team_id}", response_model=None)
async def get_team_info(team_id: int, session: AsyncSession = Depends(get_async_session)):
    """Получение инфо о команде со списком участников (вложенность)"""
    result = await session.execute(
        select(Team).where(Team.id == team_id).options(selectinload(Team.members))
    )
    team = result.scalar_one_or_none()
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    return team