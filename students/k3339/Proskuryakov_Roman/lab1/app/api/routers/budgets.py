from fastapi import APIRouter, status

from ...schemas.budget import BudgetCreate, BudgetRead, BudgetUpdate
from ..deps import BudgetDep, BudgetsDep, CurrentUserDep, PageDep

router = APIRouter(prefix="/budgets", tags=["Budgets"])


@router.get("", response_model=list[BudgetRead])
async def list_budgets(
    budgets: BudgetsDep, page: PageDep, user: CurrentUserDep
) -> list[BudgetRead]:
    return await budgets.list(offset=page.offset, limit=page.limit, user_id=user.id)


@router.get("/{item_id}", response_model=BudgetRead)
async def read_budget(budget: BudgetDep) -> BudgetRead:
    return budget


@router.post("", response_model=BudgetRead, status_code=status.HTTP_201_CREATED)
async def create_budget(
    data: BudgetCreate, budgets: BudgetsDep, user: CurrentUserDep
) -> BudgetRead:
    return await budgets.create(**data.model_dump(), user_id=user.id)


@router.patch("/{item_id}", response_model=BudgetRead)
async def update_budget(data: BudgetUpdate, budget: BudgetDep, budgets: BudgetsDep) -> BudgetRead:
    return await budgets.update(budget, **data.model_dump(exclude_unset=True))


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_budget(budget: BudgetDep, budgets: BudgetsDep) -> None:
    await budgets.delete(budget)
