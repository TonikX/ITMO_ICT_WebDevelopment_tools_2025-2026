from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.db import get_async_session
from app.models.teams import Team, TeamCreate, TeamRead, TeamUserLink, TeamReadWithMembers
from app.models.users import User
from app.models.teams import Team, TeamRead
from app.models.users import User, TeamUserLink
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
    link = TeamUserLink(team_id=team_id, user_id=user_id, role_in_team=role)
    session.add(link)
    await session.commit()
    return {"status": "User added to team", "role": role}

@router.post("/submit", response_model=SubmissionRead)
async def submit_project(
    data: SubmissionCreate, 
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(get_current_user)):
    
    submission = Submission.model_validate(data)
    session.add(submission)
    await session.commit()
    await session.refresh(submission)
    return submission

@router.get("/{team_id}", response_model=TeamReadWithMembers)
async def get_team_info(team_id: int, session: AsyncSession = Depends(get_async_session)):
    result = await session.execute(
        select(Team)
        .where(Team.id == team_id)
        .options(selectinload(Team.members)) 
    )
    team = result.scalar_one_or_none()
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    return team

@router.get("/{team_id}/full-info")
async def get_team_full_info(
    team_id: int, 
    session: AsyncSession = Depends(get_async_session)
):
    team_result = await session.execute(select(Team).where(Team.id == team_id))
    team = team_result.scalar_one_or_none()
    
    if not team:
        raise HTTPException(status_code=404, detail="Команда не найдена")

    members_result = await session.execute(
        select(User, TeamUserLink.role_in_team)
        .join(TeamUserLink)
        .where(TeamUserLink.team_id == team_id)
    )

    members_list = []
    for user, role in members_result.all():
        user_dict = {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "full_name": user.full_name,
            "contact_number": user.contact_number,
            "role_in_team": role 
        }
        members_list.append(user_dict)

    return {
        "id": team.id,
        "name": team.name,
        "description": team.description,
        "members": members_list
    }