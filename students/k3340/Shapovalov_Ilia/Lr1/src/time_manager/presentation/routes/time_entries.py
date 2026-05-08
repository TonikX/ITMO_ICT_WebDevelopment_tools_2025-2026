from typing import Annotated

from fastapi import APIRouter, Depends, status

from time_manager.application import dto
from time_manager.application.use_cases import TimeManagerUseCases
from time_manager.infra.persistence.models import TimeEntryOrm, UserOrm
from time_manager.presentation.dependencies import get_current_user, get_time_manager_use_cases
from time_manager.presentation.schemas import TimeEntryCreateSchema, TimeEntryReadSchema, TimeEntryUpdateSchema

router = APIRouter(prefix="/time-entries", tags=["time entries"])


@router.post("", response_model=TimeEntryReadSchema, status_code=status.HTTP_201_CREATED)
def create_time_entry(
    data: TimeEntryCreateSchema,
    use_cases: Annotated[TimeManagerUseCases, Depends(get_time_manager_use_cases)],
    current_user: Annotated[UserOrm, Depends(get_current_user)],
) -> TimeEntryOrm:
    return use_cases.create_time_entry(current_user.id, dto.TimeEntryCreateCommand(**data.model_dump()))


@router.get("", response_model=list[TimeEntryReadSchema])
def list_time_entries(
    use_cases: Annotated[TimeManagerUseCases, Depends(get_time_manager_use_cases)],
    current_user: Annotated[UserOrm, Depends(get_current_user)],
) -> list[TimeEntryOrm]:
    return list(use_cases.list_time_entries(current_user.id))


@router.patch("/{entry_id}", response_model=TimeEntryReadSchema)
def update_time_entry(
    entry_id: int,
    data: TimeEntryUpdateSchema,
    use_cases: Annotated[TimeManagerUseCases, Depends(get_time_manager_use_cases)],
    current_user: Annotated[UserOrm, Depends(get_current_user)],
) -> TimeEntryOrm:
    return use_cases.update_time_entry(
        entry_id,
        current_user.id,
        dto.TimeEntryUpdateCommand(**data.model_dump(exclude_unset=True)),
    )


@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_time_entry(
    entry_id: int,
    use_cases: Annotated[TimeManagerUseCases, Depends(get_time_manager_use_cases)],
    current_user: Annotated[UserOrm, Depends(get_current_user)],
) -> None:
    use_cases.delete_time_entry(entry_id, current_user.id)
