from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import selectinload
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from typing_extensions import TypedDict

from app.connection import get_session
from app.models import Team, TeamDefault, TeamMember, TeamPatch, TeamWithMembers, User

router = APIRouter(prefix="/teams", tags=["Teams"])


class TeamCreateResponse(TypedDict):
    status: int
    data: Team


class OkResponse(TypedDict):
    ok: bool


@router.get("/", response_model=List[Team])
async def list_teams(session: AsyncSession = Depends(get_session)) -> List[Team]:
    result = await session.exec(select(Team))
    return list(result.all())


@router.get("/{team_id}", response_model=TeamWithMembers)
async def get_team(
    team_id: int, session: AsyncSession = Depends(get_session)
) -> Team:
    stmt = (
        select(Team)
        .where(Team.id == team_id)
        .options(selectinload(Team.members))
    )
    result = await session.exec(stmt)
    team = result.first()
    if team is None:
        raise HTTPException(status_code=404, detail="Not found")
    return team


@router.post("/", response_model=TeamCreateResponse)
async def create_team(
    payload: TeamDefault, session: AsyncSession = Depends(get_session)
) -> TeamCreateResponse:
    team = Team(**payload.model_dump())
    session.add(team)
    await session.commit()
    await session.refresh(team)
    return {"status": 200, "data": team}


@router.patch("/{team_id}", response_model=Team)
async def patch_team(
    team_id: int,
    patch: TeamPatch,
    session: AsyncSession = Depends(get_session),
) -> Team:
    team = await session.get(Team, team_id)
    if team is None:
        raise HTTPException(status_code=404, detail="Not found")
    data = patch.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(team, key, value)
    session.add(team)
    await session.commit()
    await session.refresh(team)
    return team


@router.delete("/{team_id}", response_model=OkResponse)
async def delete_team(
    team_id: int, session: AsyncSession = Depends(get_session)
) -> OkResponse:
    team = await session.get(Team, team_id)
    if team is None:
        raise HTTPException(status_code=404, detail="Not found")
    links_result = await session.exec(
        select(TeamMember).where(TeamMember.team_id == team_id)
    )
    for link in links_result.all():
        await session.delete(link)
    await session.delete(team)
    await session.commit()
    return {"ok": True}


@router.post("/{team_id}/members/{user_id}", response_model=OkResponse)
async def add_team_member(
    team_id: int,
    user_id: int,
    session: AsyncSession = Depends(get_session),
    member_role: str = Query(default="member"),
) -> OkResponse:
    if await session.get(Team, team_id) is None:
        raise HTTPException(status_code=404, detail="Not found")
    if await session.get(User, user_id) is None:
        raise HTTPException(status_code=404, detail="Not found")
    existing_result = await session.exec(
        select(TeamMember).where(
            TeamMember.team_id == team_id,
            TeamMember.user_id == user_id,
        )
    )
    existing = existing_result.first()
    if existing is not None:
        raise HTTPException(
            status_code=400, detail="User is already a member of this team"
        )
    link = TeamMember(
        team_id=team_id,
        user_id=user_id,
        member_role=member_role,
    )
    session.add(link)
    await session.commit()
    return {"ok": True}


@router.delete("/{team_id}/members/{user_id}", response_model=OkResponse)
async def remove_team_member(
    team_id: int, user_id: int, session: AsyncSession = Depends(get_session)
) -> OkResponse:
    result = await session.exec(
        select(TeamMember).where(
            TeamMember.team_id == team_id,
            TeamMember.user_id == user_id,
        )
    )
    link = result.first()
    if link is None:
        raise HTTPException(status_code=404, detail="Not found")
    await session.delete(link)
    await session.commit()
    return {"ok": True}
