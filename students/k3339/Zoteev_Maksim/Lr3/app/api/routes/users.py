from fastapi import APIRouter, HTTPException
from sqlmodel import select

from app.api.deps import CurrentUserDep, SessionDep
from app.core.security import get_password_hash, verify_password
from app.models import User, UserInterestLink
from app.schemas.auth import ChangePasswordRequest
from app.schemas.interest import UserInterestCreate, UserInterestUpdate
from app.schemas.user import UserDetails, UserRead, UserUpdate
from app.services.auth import get_user_by_username
from app.services.serializers import get_user_with_details, serialize_user_details

router = APIRouter(prefix="/users", tags=["users"])


@router.get("", response_model=list[UserRead])
async def list_users(session: SessionDep) -> list[UserRead]:
    result = await session.exec(select(User))
    users = result.all()
    return [UserRead.model_validate(user) for user in users]


@router.get("/me", response_model=UserDetails)
async def get_me(current_user: CurrentUserDep, session: SessionDep) -> UserDetails:
    if current_user.id is None:
        raise HTTPException(status_code=500, detail="Current user id is missing")
    user = await get_user_with_details(session, current_user.id)
    return serialize_user_details(user)


@router.get("/{user_id}", response_model=UserDetails)
async def get_user(user_id: int, session: SessionDep) -> UserDetails:
    user = await get_user_with_details(session, user_id)
    return serialize_user_details(user)


@router.patch("/me", response_model=UserRead)
async def update_me(
    payload: UserUpdate,
    current_user: CurrentUserDep,
    session: SessionDep,
) -> UserRead:
    data = payload.model_dump(exclude_unset=True)

    if "username" in data and data["username"] != current_user.username:
        if await get_user_by_username(session, data["username"]):
            raise HTTPException(status_code=400, detail="Username is already taken")

    for key, value in data.items():
        setattr(current_user, key, value)

    session.add(current_user)
    await session.commit()
    await session.refresh(current_user)
    return UserRead.model_validate(current_user)


@router.post("/me/change-password")
async def change_password(
    payload: ChangePasswordRequest,
    current_user: CurrentUserDep,
    session: SessionDep,
) -> dict[str, bool]:
    if not verify_password(payload.current_password, current_user.password_hash):
        raise HTTPException(status_code=400, detail="Current password is incorrect")

    current_user.password_hash = get_password_hash(payload.new_password)
    session.add(current_user)
    await session.commit()
    return {"ok": True}


@router.delete("/me")
async def delete_me(current_user: CurrentUserDep, session: SessionDep) -> dict[str, bool]:
    await session.delete(current_user)
    await session.commit()
    return {"ok": True}


@router.post("/me/interests", response_model=UserDetails)
async def add_interest_to_me(
    payload: UserInterestCreate,
    current_user: CurrentUserDep,
    session: SessionDep,
) -> UserDetails:
    if current_user.id is None:
        raise HTTPException(status_code=500, detail="Current user id is missing")

    existing = await session.get(
        UserInterestLink, (current_user.id, payload.interest_id)
    )
    if existing:
        raise HTTPException(status_code=400, detail="Interest already added")

    link = UserInterestLink(
        user_id=current_user.id,
        interest_id=payload.interest_id,
        experience_level=payload.experience_level,
    )
    session.add(link)
    await session.commit()
    user = await get_user_with_details(session, current_user.id)
    return serialize_user_details(user)


@router.patch("/me/interests/{interest_id}", response_model=UserDetails)
async def update_my_interest(
    interest_id: int,
    payload: UserInterestUpdate,
    current_user: CurrentUserDep,
    session: SessionDep,
) -> UserDetails:
    if current_user.id is None:
        raise HTTPException(status_code=500, detail="Current user id is missing")

    link = await session.get(UserInterestLink, (current_user.id, interest_id))
    if link is None:
        raise HTTPException(status_code=404, detail="Interest link not found")

    link.experience_level = payload.experience_level
    session.add(link)
    await session.commit()
    user = await get_user_with_details(session, current_user.id)
    return serialize_user_details(user)


@router.delete("/me/interests/{interest_id}")
async def delete_my_interest(
    interest_id: int,
    current_user: CurrentUserDep,
    session: SessionDep,
) -> dict[str, bool]:
    if current_user.id is None:
        raise HTTPException(status_code=500, detail="Current user id is missing")

    link = await session.get(UserInterestLink, (current_user.id, interest_id))
    if link is None:
        raise HTTPException(status_code=404, detail="Interest link not found")
    await session.delete(link)
    await session.commit()
    return {"ok": True}
