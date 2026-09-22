from fastapi import APIRouter, status

from ...schemas.tag import TagCreate, TagRead, TagUpdate
from ..deps import CurrentUserDep, PageDep, TagDep, TagsDep

router = APIRouter(prefix="/tags", tags=["Tags"])


@router.get("", response_model=list[TagRead])
async def list_tags(tags: TagsDep, page: PageDep, _: CurrentUserDep) -> list[TagRead]:
    return await tags.list(offset=page.offset, limit=page.limit)


@router.get("/{item_id}", response_model=TagRead)
async def read_tag(tag: TagDep, _: CurrentUserDep) -> TagRead:
    return tag


@router.post("", response_model=TagRead, status_code=status.HTTP_201_CREATED)
async def create_tag(data: TagCreate, tags: TagsDep, _: CurrentUserDep) -> TagRead:
    return await tags.create(**data.model_dump())


@router.patch("/{item_id}", response_model=TagRead)
async def update_tag(data: TagUpdate, tag: TagDep, tags: TagsDep, _: CurrentUserDep) -> TagRead:
    return await tags.update(tag, **data.model_dump(exclude_unset=True))


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_tag(tag: TagDep, tags: TagsDep, _: CurrentUserDep) -> None:
    await tags.delete(tag)
