from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.api.deps import get_current_user
from app.db.session import get_session
from app.models.book import Book
from app.models.exchange import ExchangeRequest
from app.models.user import User
from app.schemas.exchange import ExchangeCreate, ExchangeRead, ExchangeUpdate

router = APIRouter(prefix="/exchanges", tags=["exchanges"])


@router.post("", response_model=ExchangeRead, status_code=status.HTTP_201_CREATED)
def create_exchange(
    payload: ExchangeCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_session)],
) -> ExchangeRequest:
    book = session.get(Book, payload.book_id)
    if book is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    if book.owner_id == current_user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot request own book")
    exchange = ExchangeRequest(
        book_id=payload.book_id,
        requester_id=current_user.id,
        message=payload.message,
    )
    session.add(exchange)
    session.commit()
    session.refresh(exchange)
    return exchange


@router.get("", response_model=list[ExchangeRead])
def list_exchanges(
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_session)],
) -> list[ExchangeRequest]:
    statement = select(ExchangeRequest).where(ExchangeRequest.requester_id == current_user.id)
    return list(session.exec(statement).all())


@router.patch("/{exchange_id}", response_model=ExchangeRead)
def update_exchange(
    exchange_id: int,
    payload: ExchangeUpdate,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_session)],
) -> ExchangeRequest:
    exchange = session.get(ExchangeRequest, exchange_id)
    if exchange is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Exchange request not found")
    if exchange.book.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only book owner can update request")
    exchange.status = payload.status
    session.add(exchange)
    session.commit()
    session.refresh(exchange)
    return exchange
