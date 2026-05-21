from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from typing_extensions import TypedDict

from app.connection import get_session
from app.models import Skill, SkillDefault, SkillPatch, UserSkillLink

router = APIRouter(prefix="/skills", tags=["Skills"])


class SkillCreateResponse(TypedDict):
    status: int
    data: Skill


class OkResponse(TypedDict):
    ok: bool


@router.get("/", response_model=List[Skill])
async def list_skills(session: AsyncSession = Depends(get_session)) -> List[Skill]:
    result = await session.exec(select(Skill))
    return list(result.all())


@router.get("/{skill_id}", response_model=Skill)
async def get_skill(
    skill_id: int, session: AsyncSession = Depends(get_session)
) -> Skill:
    skill = await session.get(Skill, skill_id)
    if skill is None:
        raise HTTPException(status_code=404, detail="Not found")
    return skill


@router.post("/", response_model=SkillCreateResponse)
async def create_skill(
    payload: SkillDefault, session: AsyncSession = Depends(get_session)
) -> SkillCreateResponse:
    skill = Skill(**payload.model_dump())
    session.add(skill)
    await session.commit()
    await session.refresh(skill)
    return {"status": 200, "data": skill}


@router.patch("/{skill_id}", response_model=Skill)
async def patch_skill(
    skill_id: int,
    patch: SkillPatch,
    session: AsyncSession = Depends(get_session),
) -> Skill:
    skill = await session.get(Skill, skill_id)
    if skill is None:
        raise HTTPException(status_code=404, detail="Not found")
    data = patch.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(skill, key, value)
    session.add(skill)
    await session.commit()
    await session.refresh(skill)
    return skill


@router.delete("/{skill_id}", response_model=OkResponse)
async def delete_skill(
    skill_id: int, session: AsyncSession = Depends(get_session)
) -> OkResponse:
    skill = await session.get(Skill, skill_id)
    if skill is None:
        raise HTTPException(status_code=404, detail="Not found")
    links_result = await session.exec(
        select(UserSkillLink).where(UserSkillLink.skill_id == skill_id)
    )
    for link in links_result.all():
        await session.delete(link)
    await session.delete(skill)
    await session.commit()
    return {"ok": True}
