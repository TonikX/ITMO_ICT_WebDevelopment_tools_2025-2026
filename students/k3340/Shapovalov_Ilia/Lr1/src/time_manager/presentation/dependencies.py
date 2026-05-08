from typing import Annotated, cast

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from time_manager.application.use_cases import AuthUseCases, TimeManagerUseCases
from time_manager.infra.config import settings
from time_manager.infra.persistence.database import get_session
from time_manager.infra.persistence.models import UserOrm
from time_manager.infra.persistence.unit_of_work import SqlAlchemyUnitOfWork
from time_manager.infra.security import Pbkdf2PasswordHasher, PyJwtTokenProvider

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_uow(session: Annotated[Session, Depends(get_session)]) -> SqlAlchemyUnitOfWork:
    return SqlAlchemyUnitOfWork(session)


def get_auth_use_cases(uow: Annotated[SqlAlchemyUnitOfWork, Depends(get_uow)]) -> AuthUseCases:
    return AuthUseCases(uow, Pbkdf2PasswordHasher(), PyJwtTokenProvider())


def get_time_manager_use_cases(uow: Annotated[SqlAlchemyUnitOfWork, Depends(get_uow)]) -> TimeManagerUseCases:
    return TimeManagerUseCases(uow)


def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    uow: Annotated[SqlAlchemyUnitOfWork, Depends(get_uow)],
) -> UserOrm:
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.jwt_algorithm])
        subject = cast(str, payload.get("sub"))
        user_id = int(subject)
    except (jwt.PyJWTError, TypeError, ValueError):
        raise credentials_error from None
    user = cast(UserOrm | None, uow.users.get_by_id(user_id))
    if user is None:
        raise credentials_error
    return user
