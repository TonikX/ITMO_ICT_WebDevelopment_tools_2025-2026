from typing import Annotated

from fastapi import APIRouter, Depends, status

from time_manager.application import dto
from time_manager.application.use_cases import TimeManagerUseCases
from time_manager.infra.persistence.models import TaskOrm, TaskTagOrm, UserOrm
from time_manager.presentation.dependencies import get_current_user, get_time_manager_use_cases
from time_manager.presentation.schemas import (
    TaskCreateSchema,
    TaskDetailsSchema,
    TaskReadSchema,
    TaskTagCreateSchema,
    TaskTagReadSchema,
    TaskUpdateSchema,
)

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=TaskReadSchema, status_code=status.HTTP_201_CREATED)
def create_task(
    data: TaskCreateSchema,
    use_cases: Annotated[TimeManagerUseCases, Depends(get_time_manager_use_cases)],
    current_user: Annotated[UserOrm, Depends(get_current_user)],
) -> TaskOrm:
    return use_cases.create_task(current_user.id, dto.TaskCreateCommand(**data.model_dump()))


@router.get("", response_model=list[TaskReadSchema])
def list_tasks(
    use_cases: Annotated[TimeManagerUseCases, Depends(get_time_manager_use_cases)],
    current_user: Annotated[UserOrm, Depends(get_current_user)],
) -> list[TaskOrm]:
    return list(use_cases.list_tasks(current_user.id))


@router.get("/{task_id}", response_model=TaskDetailsSchema)
def get_task(
    task_id: int,
    use_cases: Annotated[TimeManagerUseCases, Depends(get_time_manager_use_cases)],
    current_user: Annotated[UserOrm, Depends(get_current_user)],
) -> TaskOrm:
    return use_cases.get_task(task_id, current_user.id)


@router.patch("/{task_id}", response_model=TaskReadSchema)
def update_task(
    task_id: int,
    data: TaskUpdateSchema,
    use_cases: Annotated[TimeManagerUseCases, Depends(get_time_manager_use_cases)],
    current_user: Annotated[UserOrm, Depends(get_current_user)],
) -> TaskOrm:
    return use_cases.update_task(task_id, current_user.id, dto.TaskUpdateCommand(**data.model_dump(exclude_unset=True)))


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    use_cases: Annotated[TimeManagerUseCases, Depends(get_time_manager_use_cases)],
    current_user: Annotated[UserOrm, Depends(get_current_user)],
) -> None:
    use_cases.delete_task(task_id, current_user.id)


@router.post("/{task_id}/tags", response_model=TaskTagReadSchema, status_code=status.HTTP_201_CREATED)
def attach_tag(
    task_id: int,
    data: TaskTagCreateSchema,
    use_cases: Annotated[TimeManagerUseCases, Depends(get_time_manager_use_cases)],
    current_user: Annotated[UserOrm, Depends(get_current_user)],
) -> TaskTagOrm:
    return use_cases.attach_tag(task_id, current_user.id, dto.TaskTagCommand(**data.model_dump()))
