from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import selectinload
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from typing_extensions import TypedDict

from app.connection import get_session
from app.models import (
    RoleType,
    Skill,
    TeamMember,
    User,
    UserDefault,
    UserPatch,
    UserSkillLink,
    UserWithSkills,
)

router = APIRouter(prefix="/users", tags=["Users"])


class UserCreateResponse(TypedDict):
    status: int
    data: User


class OkResponse(TypedDict):
    ok: bool


@router.get("/", response_model=List[User])
async def list_users(session: AsyncSession = Depends(get_session)) -> List[User]:
    result = await session.exec(select(User))
    return list(result.all())


@router.get("/search", response_model=List[User])
async def search_users(
    session: AsyncSession = Depends(get_session),
    role: Optional[RoleType] = Query(default=None),
    skill: Optional[str] = Query(default=None, description="Skill name, e.g. Python"),
) -> List[User]:
    stmt = select(User)
    if skill is not None:
        stmt = (
            stmt.join(UserSkillLink, User.id == UserSkillLink.user_id)
            .join(Skill, UserSkillLink.skill_id == Skill.id)
            .where(Skill.name == skill)
        )
    if role is not None:
        stmt = stmt.where(User.role == role)
    if skill is not None:
        stmt = stmt.distinct()
    result = await session.exec(stmt)
    return list(result.all())


@router.get("/{user_id}", response_model=UserWithSkills)
async def get_user(
    user_id: int, session: AsyncSession = Depends(get_session)
) -> User:
    stmt = (
        select(User)
        .where(User.id == user_id)
        .options(selectinload(User.skills))
    )
    result = await session.exec(stmt)
    user = result.first()
    if user is None:
        raise HTTPException(status_code=404, detail="Not found")
    return user


@router.post("/", response_model=UserCreateResponse)
async def create_user(
    payload: UserDefault, session: AsyncSession = Depends(get_session)
) -> UserCreateResponse:
    user = User(**payload.model_dump())
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return {"status": 200, "data": user}


@router.patch("/{user_id}", response_model=UserDefault)
async def patch_user(
    user_id: int,
    patch: UserPatch,
    session: AsyncSession = Depends(get_session),
) -> UserDefault:
    user = await session.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="Not found")
    data = patch.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(user, key, value)
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return UserDefault.model_validate(user)


@router.delete("/{user_id}", response_model=OkResponse)
async def delete_user(
    user_id: int, session: AsyncSession = Depends(get_session)
) -> OkResponse:
    user = await session.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="Not found")
    skill_links = await session.exec(
        select(UserSkillLink).where(UserSkillLink.user_id == user_id)
    )
    for link in skill_links.all():
        await session.delete(link)
    team_links = await session.exec(
        select(TeamMember).where(TeamMember.user_id == user_id)
    )
    for link in team_links.all():
        await session.delete(link)
    await session.delete(user)
    await session.commit()
    return {"ok": True}


@router.post("/{user_id}/skills/{skill_id}", response_model=OkResponse)
async def add_user_skill(
    user_id: int,
    skill_id: int,
    session: AsyncSession = Depends(get_session),
    proficiency_level: str = Query(default="beginner"),
) -> OkResponse:
    if await session.get(User, user_id) is None:
        raise HTTPException(status_code=404, detail="Not found")
    if await session.get(Skill, skill_id) is None:
        raise HTTPException(status_code=404, detail="Not found")
    existing_result = await session.exec(
        select(UserSkillLink).where(
            UserSkillLink.user_id == user_id,
            UserSkillLink.skill_id == skill_id,
        )
    )
    existing = existing_result.first()
    if existing is not None:
        raise HTTPException(
            status_code=400, detail="User already has this skill link"
        )
    link = UserSkillLink(
        user_id=user_id,
        skill_id=skill_id,
        proficiency_level=proficiency_level,
    )
    session.add(link)
    await session.commit()
    return {"ok": True}


@router.delete("/{user_id}/skills/{skill_id}", response_model=OkResponse)
async def remove_user_skill(
    user_id: int, skill_id: int, session: AsyncSession = Depends(get_session)
) -> OkResponse:
    result = await session.exec(
        select(UserSkillLink).where(
            UserSkillLink.user_id == user_id,
            UserSkillLink.skill_id == skill_id,
        )
    )
    link = result.first()
    if link is None:
        raise HTTPException(status_code=404, detail="Not found")
    await session.delete(link)
    await session.commit()
    return {"ok": True}
