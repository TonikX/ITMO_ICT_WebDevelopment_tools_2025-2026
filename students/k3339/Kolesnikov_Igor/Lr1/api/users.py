from fastapi import APIRouter, Depends

from auth.dependencies import get_current_active_user
from models import User
from schemas import UserPublic

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserPublic)
def read_current_user(
    current_user: User = Depends(get_current_active_user),
) -> User:
    return current_user
