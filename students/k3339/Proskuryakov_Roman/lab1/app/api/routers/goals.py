from fastapi import APIRouter, status

from ...schemas.goal import GoalCreate, GoalRead, GoalUpdate
from ..deps import CurrentUserDep, GoalDep, GoalsDep, PageDep

router = APIRouter(prefix="/goals", tags=["Goals"])


@router.get("", response_model=list[GoalRead])
async def list_goals(goals: GoalsDep, page: PageDep, user: CurrentUserDep) -> list[GoalRead]:
    return await goals.list(offset=page.offset, limit=page.limit, user_id=user.id)


@router.get("/{item_id}", response_model=GoalRead)
async def read_goal(goal: GoalDep) -> GoalRead:
    return goal


@router.post("", response_model=GoalRead, status_code=status.HTTP_201_CREATED)
async def create_goal(data: GoalCreate, goals: GoalsDep, user: CurrentUserDep) -> GoalRead:
    return await goals.create(**data.model_dump(), user_id=user.id)


@router.patch("/{item_id}", response_model=GoalRead)
async def update_goal(data: GoalUpdate, goal: GoalDep, goals: GoalsDep) -> GoalRead:
    return await goals.update(goal, **data.model_dump(exclude_unset=True))


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_goal(goal: GoalDep, goals: GoalsDep) -> None:
    await goals.delete(goal)
