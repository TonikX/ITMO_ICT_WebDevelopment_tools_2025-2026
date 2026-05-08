from typing import Annotated

from fastapi import APIRouter, Depends, status

from time_manager.application import dto
from time_manager.application.use_cases import AuthUseCases
from time_manager.infra.persistence.models import UserOrm
from time_manager.presentation.dependencies import get_auth_use_cases, get_current_user
from time_manager.presentation.schemas import (
    PasswordChangeSchema,
    TokenResponse,
    UserCreateSchema,
    UserLoginSchema,
    UserReadSchema,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserReadSchema, status_code=status.HTTP_201_CREATED)
def register(data: UserCreateSchema, use_cases: Annotated[AuthUseCases, Depends(get_auth_use_cases)]) -> UserOrm:
    return use_cases.register(dto.RegisterUserCommand(**data.model_dump()))


@router.post("/login", response_model=TokenResponse)
def login(data: UserLoginSchema, use_cases: Annotated[AuthUseCases, Depends(get_auth_use_cases)]) -> TokenResponse:
    token = use_cases.login(dto.LoginCommand(**data.model_dump()))
    return TokenResponse(access_token=token)


@router.get("/me", response_model=UserReadSchema)
def me(current_user: Annotated[UserOrm, Depends(get_current_user)]) -> UserOrm:
    return current_user


@router.get("/users", response_model=list[UserReadSchema])
def users(
    use_cases: Annotated[AuthUseCases, Depends(get_auth_use_cases)], _: Annotated[UserOrm, Depends(get_current_user)]
) -> list[UserOrm]:
    return list(use_cases.list_users())


@router.patch("/change-password", response_model=UserReadSchema)
def change_password(
    data: PasswordChangeSchema,
    use_cases: Annotated[AuthUseCases, Depends(get_auth_use_cases)],
    current_user: Annotated[UserOrm, Depends(get_current_user)],
) -> UserOrm:
    return use_cases.change_password(current_user, dto.ChangePasswordCommand(**data.model_dump()))
