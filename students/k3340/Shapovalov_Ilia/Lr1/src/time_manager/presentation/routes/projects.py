from typing import Annotated

from fastapi import APIRouter, Depends, status

from time_manager.application import dto
from time_manager.application.use_cases import TimeManagerUseCases
from time_manager.infra.persistence.models import ProjectOrm, UserOrm
from time_manager.presentation.dependencies import get_current_user, get_time_manager_use_cases
from time_manager.presentation.schemas import (
    ProjectCreateSchema,
    ProjectDetailsSchema,
    ProjectReadSchema,
    ProjectUpdateSchema,
)

router = APIRouter(prefix="/projects", tags=["projects"])


@router.post("", response_model=ProjectReadSchema, status_code=status.HTTP_201_CREATED)
def create_project(
    data: ProjectCreateSchema,
    use_cases: Annotated[TimeManagerUseCases, Depends(get_time_manager_use_cases)],
    current_user: Annotated[UserOrm, Depends(get_current_user)],
) -> ProjectOrm:
    return use_cases.create_project(current_user.id, dto.ProjectCreateCommand(**data.model_dump()))


@router.get("", response_model=list[ProjectReadSchema])
def list_projects(
    use_cases: Annotated[TimeManagerUseCases, Depends(get_time_manager_use_cases)],
    current_user: Annotated[UserOrm, Depends(get_current_user)],
) -> list[ProjectOrm]:
    return list(use_cases.list_projects(current_user.id))


@router.get("/{project_id}", response_model=ProjectDetailsSchema)
def get_project(
    project_id: int,
    use_cases: Annotated[TimeManagerUseCases, Depends(get_time_manager_use_cases)],
    current_user: Annotated[UserOrm, Depends(get_current_user)],
) -> ProjectOrm:
    return use_cases.get_project(project_id, current_user.id)


@router.patch("/{project_id}", response_model=ProjectReadSchema)
def update_project(
    project_id: int,
    data: ProjectUpdateSchema,
    use_cases: Annotated[TimeManagerUseCases, Depends(get_time_manager_use_cases)],
    current_user: Annotated[UserOrm, Depends(get_current_user)],
) -> ProjectOrm:
    return use_cases.update_project(
        project_id, current_user.id, dto.ProjectUpdateCommand(**data.model_dump(exclude_unset=True))
    )


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: int,
    use_cases: Annotated[TimeManagerUseCases, Depends(get_time_manager_use_cases)],
    current_user: Annotated[UserOrm, Depends(get_current_user)],
) -> None:
    use_cases.delete_project(project_id, current_user.id)
