from fastapi import APIRouter, status

from ...core.exceptions import ConflictError, UnauthorizedError
from ...core.security import create_access_token, verify_password
from ...schemas.user import LoginRequest, TokenResponse, UserCreate, UserRead
from ..deps import UsersDep

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def register(data: UserCreate, users: UsersDep) -> UserRead:
    if await users.get_by_username(data.username):
        raise ConflictError("Username already taken")
    if await users.get_by_email(data.email):
        raise ConflictError("Email already registered")
    return await users.register(data)


@router.post("/login", response_model=TokenResponse)
async def login(data: LoginRequest, users: UsersDep) -> TokenResponse:
    user = await users.get_by_username(data.username)
    # verify_password вызываем только при найденном пользователе, но ответ
    # в обоих случаях одинаковый — чтобы нельзя было перебрать логины.
    if user is None or not verify_password(data.password, user.hashed_password):
        raise UnauthorizedError("Invalid credentials")
    return TokenResponse(access_token=create_access_token(user.id))
