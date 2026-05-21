from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import selectinload
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from typing_extensions import TypedDict

from app.connection import get_session
from app.models import (
    Project,
    ProjectDefault,
    ProjectPatch,
    ProjectWithTeams,
    Team,
    TeamMember,
)

router = APIRouter(prefix="/projects", tags=["Projects"])


class ProjectCreateResponse(TypedDict):
    status: int
    data: Project


class OkResponse(TypedDict):
    ok: bool


@router.get("/", response_model=List[Project])
async def list_projects(
    session: AsyncSession = Depends(get_session),
) -> List[Project]:
    result = await session.exec(select(Project))
    return list(result.all())


@router.get("/search", response_model=List[Project])
async def search_projects(
    session: AsyncSession = Depends(get_session),
    status: Optional[str] = Query(default=None),
) -> List[Project]:
    stmt = select(Project)
    if status is not None:
        stmt = stmt.where(Project.status == status)
    result = await session.exec(stmt)
    return list(result.all())


@router.get("/{project_id}", response_model=ProjectWithTeams)
async def get_project(
    project_id: int, session: AsyncSession = Depends(get_session)
) -> Project:
    stmt = (
        select(Project)
        .where(Project.id == project_id)
        .options(selectinload(Project.teams))
    )
    result = await session.exec(stmt)
    project = result.first()
    if project is None:
        raise HTTPException(status_code=404, detail="Not found")
    return project


@router.post("/", response_model=ProjectCreateResponse)
async def create_project(
    payload: ProjectDefault, session: AsyncSession = Depends(get_session)
) -> ProjectCreateResponse:
    project = Project(**payload.model_dump())
    session.add(project)
    await session.commit()
    await session.refresh(project)
    return {"status": 200, "data": project}


@router.patch("/{project_id}", response_model=ProjectDefault)
async def patch_project(
    project_id: int,
    patch: ProjectPatch,
    session: AsyncSession = Depends(get_session),
) -> ProjectDefault:
    project = await session.get(Project, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Not found")
    data = patch.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(project, key, value)
    session.add(project)
    await session.commit()
    await session.refresh(project)
    return ProjectDefault.model_validate(project)


@router.delete("/{project_id}", response_model=OkResponse)
async def delete_project(
    project_id: int, session: AsyncSession = Depends(get_session)
) -> OkResponse:
    project = await session.get(Project, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Not found")
    teams_result = await session.exec(
        select(Team).where(Team.project_id == project_id)
    )
    for team in teams_result.all():
        members_result = await session.exec(
            select(TeamMember).where(TeamMember.team_id == team.id)
        )
        for link in members_result.all():
            await session.delete(link)
        await session.delete(team)
    await session.delete(project)
    await session.commit()
    return {"ok": True}
