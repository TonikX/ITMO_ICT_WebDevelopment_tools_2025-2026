from typing import Annotated

from fastapi import APIRouter, Depends, status

from time_manager.application import dto
from time_manager.application.use_cases import TimeManagerUseCases
from time_manager.infra.persistence.models import TagOrm, UserOrm
from time_manager.presentation.dependencies import get_current_user, get_time_manager_use_cases
from time_manager.presentation.schemas import TagCreateSchema, TagReadSchema

router = APIRouter(prefix="/tags", tags=["tags"])


@router.post("", response_model=TagReadSchema, status_code=status.HTTP_201_CREATED)
def create_tag(
    data: TagCreateSchema,
    use_cases: Annotated[TimeManagerUseCases, Depends(get_time_manager_use_cases)],
    _: Annotated[UserOrm, Depends(get_current_user)],
) -> TagOrm:
    return use_cases.create_tag(dto.TagCreateCommand(**data.model_dump()))


@router.get("", response_model=list[TagReadSchema])
def list_tags(
    use_cases: Annotated[TimeManagerUseCases, Depends(get_time_manager_use_cases)],
    _: Annotated[UserOrm, Depends(get_current_user)],
) -> list[TagOrm]:
    return list(use_cases.list_tags())
