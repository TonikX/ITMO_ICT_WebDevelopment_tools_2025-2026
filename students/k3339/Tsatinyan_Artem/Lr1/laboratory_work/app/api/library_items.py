from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session, select

from app.db.connection import get_session
from app.dependencies import get_current_user
from app.models import Book, LibraryItem, LibraryItemCreate, LibraryItemReadWithRelations, LibraryItemUpdate, User

router = APIRouter(prefix="/library-items", tags=["library-items"])


@router.get("", response_model=list[LibraryItem])
def library_items_list(session: Session = Depends(get_session)) -> list[LibraryItem]:
    return session.exec(select(LibraryItem)).all()


@router.get("/search", response_model=list[LibraryItemReadWithRelations])
def library_items_search(
    query: str | None = Query(default=None),
    city: str | None = Query(default=None),
    genre_id: int | None = Query(default=None),
    available_only: bool = Query(default=True),
    session: Session = Depends(get_session),
) -> list[LibraryItem]:
    items = session.exec(select(LibraryItem)).all()
    filtered_items: list[LibraryItem] = []

    for item in items:
        if available_only and not item.is_available:
            continue
        if query and query.lower() not in f"{item.book.title} {item.book.author}".lower():
            continue
        if city and item.owner.city.lower() != city.lower():
            continue
        if genre_id and all(link.genre_id != genre_id for link in item.book.genre_links):
            continue
        filtered_items.append(item)

    return filtered_items


@router.get("/{item_id}", response_model=LibraryItemReadWithRelations)
def library_items_get(item_id: int, session: Session = Depends(get_session)) -> LibraryItem:
    item = session.get(LibraryItem, item_id)
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Library item not found")
    return item


@router.post("", response_model=LibraryItemReadWithRelations)
def library_items_create(
    payload: LibraryItemCreate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
) -> LibraryItem:
    if not session.get(Book, payload.book_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")

    item = LibraryItem(
        owner_id=current_user.id,
        book_id=payload.book_id,
        condition=payload.condition,
        is_available=payload.is_available,
        notes=payload.notes,
    )
    session.add(item)
    session.commit()
    session.refresh(item)
    return item


@router.patch("/{item_id}", response_model=LibraryItemReadWithRelations)
def library_items_update(
    item_id: int,
    payload: LibraryItemUpdate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
) -> LibraryItem:
    db_item = session.get(LibraryItem, item_id)
    if not db_item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Library item not found")
    if db_item.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the owner can edit this item")

    if payload.book_id is not None and not session.get(Book, payload.book_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")

    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(db_item, key, value)

    session.add(db_item)
    session.commit()
    session.refresh(db_item)
    return db_item


@router.delete("/{item_id}")
def library_items_delete(
    item_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
) -> dict[str, bool]:
    item = session.get(LibraryItem, item_id)
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Library item not found")
    if item.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the owner can delete this item")

    session.delete(item)
    session.commit()
    return {"ok": True}
