from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from app.db.connection import get_session
from app.models import (
    ExchangeRequest,
    ExchangeRequestCreate,
    ExchangeRequestReadWithRelations,
    ExchangeRequestUpdate,
    LibraryItem,
    User,
)

router = APIRouter(prefix="/exchange-requests", tags=["exchange-requests"])


@router.get("")
def exchange_requests_list(session: Session = Depends(get_session)) -> list[ExchangeRequest]:
    return session.exec(select(ExchangeRequest)).all()


@router.get("/{request_id}", response_model=ExchangeRequestReadWithRelations)
def exchange_requests_get(
    request_id: int, session: Session = Depends(get_session)
) -> ExchangeRequest:
    exchange_request = session.get(ExchangeRequest, request_id)
    if not exchange_request:
        raise HTTPException(status_code=404, detail="Exchange request not found")
    return exchange_request


@router.post("")
def exchange_requests_create(
    exchange_request: ExchangeRequestCreate, session: Session = Depends(get_session)
) -> ExchangeRequest:
    if not session.get(User, exchange_request.requester_id):
        raise HTTPException(status_code=404, detail="Requester not found")
    if not session.get(LibraryItem, exchange_request.requested_item_id):
        raise HTTPException(status_code=404, detail="Requested item not found")
    if exchange_request.offered_item_id is not None and not session.get(
        LibraryItem, exchange_request.offered_item_id
    ):
        raise HTTPException(status_code=404, detail="Offered item not found")

    db_request = ExchangeRequest.model_validate(exchange_request)
    session.add(db_request)
    session.commit()
    session.refresh(db_request)
    return db_request


@router.patch("/{request_id}")
def exchange_requests_update(
    request_id: int,
    exchange_request: ExchangeRequestUpdate,
    session: Session = Depends(get_session),
) -> ExchangeRequest:
    db_request = session.get(ExchangeRequest, request_id)
    if not db_request:
        raise HTTPException(status_code=404, detail="Exchange request not found")

    request_data = exchange_request.model_dump(exclude_unset=True)
    if "requester_id" in request_data and not session.get(User, request_data["requester_id"]):
        raise HTTPException(status_code=404, detail="Requester not found")
    if "requested_item_id" in request_data and not session.get(
        LibraryItem, request_data["requested_item_id"]
    ):
        raise HTTPException(status_code=404, detail="Requested item not found")
    if (
        "offered_item_id" in request_data
        and request_data["offered_item_id"] is not None
        and not session.get(LibraryItem, request_data["offered_item_id"])
    ):
        raise HTTPException(status_code=404, detail="Offered item not found")

    for key, value in request_data.items():
        setattr(db_request, key, value)

    session.add(db_request)
    session.commit()
    session.refresh(db_request)
    return db_request


@router.delete("/{request_id}")
def exchange_requests_delete(
    request_id: int, session: Session = Depends(get_session)
) -> dict[str, bool]:
    exchange_request = session.get(ExchangeRequest, request_id)
    if not exchange_request:
        raise HTTPException(status_code=404, detail="Exchange request not found")

    session.delete(exchange_request)
    session.commit()
    return {"ok": True}
