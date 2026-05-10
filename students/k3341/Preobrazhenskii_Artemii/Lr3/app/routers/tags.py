from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.deps import get_current_user
from app.models.models import Tag, User
from app.schemas import TagCreate, TagPublic, TagUpdate

router = APIRouter()


@router.post("", response_model=TagPublic, status_code=status.HTTP_201_CREATED)
async def create_tag(body: TagCreate, db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)) -> TagPublic:
    tag = Tag(name=body.name.strip())
    db.add(tag)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Tag exists") from None
    await db.refresh(tag)
    return TagPublic.model_validate(tag)


@router.get("", response_model=list[TagPublic])
async def list_tags(db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)) -> list[TagPublic]:
    rows = (await db.scalars(select(Tag).order_by(Tag.name))).all()
    return [TagPublic.model_validate(t) for t in rows]


@router.get("/{tag_id}", response_model=TagPublic)
async def get_tag(tag_id: int, db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)) -> TagPublic:
    tag = await db.get(Tag, tag_id)
    if tag is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
    return TagPublic.model_validate(tag)


@router.put("/{tag_id}", response_model=TagPublic)
async def update_tag(
    tag_id: int,
    body: TagUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> TagPublic:
    tag = await db.get(Tag, tag_id)
    if tag is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
    tag.name = body.name.strip()
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Tag exists") from None
    await db.refresh(tag)
    return TagPublic.model_validate(tag)


@router.delete("/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_tag(tag_id: int, db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)) -> None:
    tag = await db.get(Tag, tag_id)
    if tag is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
    await db.delete(tag)
    await db.commit()
