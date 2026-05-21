from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from app.db.connection import get_session
from app.models import (
    Book,
    LibraryItem,
    LibraryItemCreate,
    LibraryItemReadWithRelations,
    LibraryItemUpdate,
    User,
)

router = APIRouter(prefix="/library-items", tags=["library-items"])


@router.get("")
def library_items_list(session: Session = Depends(get_session)) -> list[LibraryItem]:
    return session.exec(select(LibraryItem)).all()


@router.get("/{item_id}", response_model=LibraryItemReadWithRelations)
def library_items_get(item_id: int, session: Session = Depends(get_session)) -> LibraryItem:
    item = session.get(LibraryItem, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Library item not found")
    return item


@router.post("")
def library_items_create(
    item: LibraryItemCreate, session: Session = Depends(get_session)
) -> LibraryItem:
    if not session.get(User, item.owner_id):
        raise HTTPException(status_code=404, detail="Owner not found")
    if not session.get(Book, item.book_id):
        raise HTTPException(status_code=404, detail="Book not found")

    db_item = LibraryItem.model_validate(item)
    session.add(db_item)
    session.commit()
    session.refresh(db_item)
    return db_item


@router.patch("/{item_id}")
def library_items_update(
    item_id: int, item: LibraryItemUpdate, session: Session = Depends(get_session)
) -> LibraryItem:
    db_item = session.get(LibraryItem, item_id)
    if not db_item:
        raise HTTPException(status_code=404, detail="Library item not found")

    item_data = item.model_dump(exclude_unset=True)
    if "owner_id" in item_data and not session.get(User, item_data["owner_id"]):
        raise HTTPException(status_code=404, detail="Owner not found")
    if "book_id" in item_data and not session.get(Book, item_data["book_id"]):
        raise HTTPException(status_code=404, detail="Book not found")

    for key, value in item_data.items():
        setattr(db_item, key, value)

    session.add(db_item)
    session.commit()
    session.refresh(db_item)
    return db_item


@router.delete("/{item_id}")
def library_items_delete(item_id: int, session: Session = Depends(get_session)) -> dict[str, bool]:
    item = session.get(LibraryItem, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Library item not found")

    session.delete(item)
    session.commit()
    return {"ok": True}
