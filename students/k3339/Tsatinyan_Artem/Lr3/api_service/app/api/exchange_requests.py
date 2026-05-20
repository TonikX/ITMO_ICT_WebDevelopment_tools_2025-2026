from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.db.connection import get_session
from app.dependencies import get_current_user
from app.models import (
    ExchangeRequest,
    ExchangeRequestCreate,
    ExchangeRequestReadWithRelations,
    ExchangeRequestUpdate,
    LibraryItem,
    User,
)

router = APIRouter(prefix="/exchange-requests", tags=["exchange-requests"])


@router.get("", response_model=list[ExchangeRequest])
def exchange_requests_list(session: Session = Depends(get_session)) -> list[ExchangeRequest]:
    return session.exec(select(ExchangeRequest)).all()


@router.get("/{request_id}", response_model=ExchangeRequestReadWithRelations)
def exchange_requests_get(request_id: int, session: Session = Depends(get_session)) -> ExchangeRequest:
    exchange_request = session.get(ExchangeRequest, request_id)
    if not exchange_request:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Exchange request not found")
    return exchange_request


@router.post("", response_model=ExchangeRequestReadWithRelations)
def exchange_requests_create(
    payload: ExchangeRequestCreate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
) -> ExchangeRequest:
    requested_item = session.get(LibraryItem, payload.requested_item_id)
    if not requested_item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Requested item not found")
    if requested_item.owner_id == current_user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot request your own book")

    if payload.offered_item_id is not None:
        offered_item = session.get(LibraryItem, payload.offered_item_id)
        if not offered_item:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Offered item not found")
        if offered_item.owner_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Can offer only your own book")

    exchange_request = ExchangeRequest(
        requester_id=current_user.id,
        requested_item_id=payload.requested_item_id,
        offered_item_id=payload.offered_item_id,
        message=payload.message,
        status="pending",
    )
    session.add(exchange_request)
    session.commit()
    session.refresh(exchange_request)
    return exchange_request


@router.patch("/{request_id}", response_model=ExchangeRequestReadWithRelations)
def exchange_requests_update(
    request_id: int,
    payload: ExchangeRequestUpdate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
) -> ExchangeRequest:
    exchange_request = session.get(ExchangeRequest, request_id)
    if not exchange_request:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Exchange request not found")

    requested_item_owner_id = exchange_request.requested_item.owner_id
    is_requester = exchange_request.requester_id == current_user.id
    is_requested_item_owner = requested_item_owner_id == current_user.id

    if not is_requester and not is_requested_item_owner:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")

    update_data = payload.model_dump(exclude_unset=True)

    if "offered_item_id" in update_data and update_data["offered_item_id"] is not None:
        offered_item = session.get(LibraryItem, update_data["offered_item_id"])
        if not offered_item:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Offered item not found")
        if offered_item.owner_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Can offer only your own book")

    if is_requester:
        invalid_fields = set(update_data) - {"offered_item_id", "message"}
        if invalid_fields:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Requester can update only offered item and message",
            )

    if is_requested_item_owner and "status" in update_data:
        if update_data["status"] not in {"approved", "rejected", "completed", "pending"}:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid exchange status")
    elif is_requested_item_owner:
        invalid_fields = set(update_data) - {"status"}
        if invalid_fields:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Owner of requested item can update only the status",
            )

    for key, value in update_data.items():
        setattr(exchange_request, key, value)

    session.add(exchange_request)
    session.commit()
    session.refresh(exchange_request)
    return exchange_request


@router.delete("/{request_id}")
def exchange_requests_delete(
    request_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
) -> dict[str, bool]:
    exchange_request = session.get(ExchangeRequest, request_id)
    if not exchange_request:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Exchange request not found")

    if exchange_request.requester_id != current_user.id and exchange_request.requested_item.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")

    session.delete(exchange_request)
    session.commit()
    return {"ok": True}
