from fastapi import APIRouter, status

from ...schemas.category import CategoryCreate, CategoryRead, CategoryUpdate
from ..deps import CategoriesDep, CategoryDep, CurrentUserDep, PageDep

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get("", response_model=list[CategoryRead])
async def list_categories(
    categories: CategoriesDep, page: PageDep, _: CurrentUserDep
) -> list[CategoryRead]:
    return await categories.list(offset=page.offset, limit=page.limit)


@router.get("/{item_id}", response_model=CategoryRead)
async def read_category(category: CategoryDep, _: CurrentUserDep) -> CategoryRead:
    return category


@router.post("", response_model=CategoryRead, status_code=status.HTTP_201_CREATED)
async def create_category(
    data: CategoryCreate, categories: CategoriesDep, _: CurrentUserDep
) -> CategoryRead:
    return await categories.create(**data.model_dump())


@router.patch("/{item_id}", response_model=CategoryRead)
async def update_category(
    data: CategoryUpdate, category: CategoryDep, categories: CategoriesDep, _: CurrentUserDep
) -> CategoryRead:
    return await categories.update(category, **data.model_dump(exclude_unset=True))


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_category(
    category: CategoryDep, categories: CategoriesDep, _: CurrentUserDep
) -> None:
    await categories.delete(category)
