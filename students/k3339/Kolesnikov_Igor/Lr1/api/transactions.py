from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from database.connection import get_session
from models import Tag, Transaction, TransactionTagLink
from schemas import (
    TagLinkRead,
    TransactionCreate,
    TransactionRead,
    TransactionReadDetailed,
    TransactionTagAttach,
)

router = APIRouter(prefix="/transactions", tags=["transactions"])


@router.get("", response_model=list[TransactionRead])
def list_transactions(session: Session = Depends(get_session)):
    return session.exec(select(Transaction)).all()


@router.get("/{transaction_id}", response_model=TransactionReadDetailed)
def get_transaction(transaction_id: int, session: Session = Depends(get_session)):
    transaction = session.get(Transaction, transaction_id)
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return transaction


@router.post("", response_model=TransactionRead, status_code=201)
def create_transaction(
    data: TransactionCreate, session: Session = Depends(get_session)
):
    transaction = Transaction.model_validate(data)
    session.add(transaction)
    session.commit()
    session.refresh(transaction)
    return transaction


@router.put("/{transaction_id}", response_model=TransactionRead)
def update_transaction(
    transaction_id: int,
    data: TransactionCreate,
    session: Session = Depends(get_session),
):
    transaction = session.get(Transaction, transaction_id)
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(transaction, key, value)
    session.add(transaction)
    session.commit()
    session.refresh(transaction)
    return transaction


@router.delete("/{transaction_id}")
def delete_transaction(transaction_id: int, session: Session = Depends(get_session)):
    transaction = session.get(Transaction, transaction_id)
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    session.delete(transaction)
    session.commit()
    return {"deleted": transaction_id}


# ----------- Many-to-many: теги операции через TransactionTagLink -----------
@router.post(
    "/{transaction_id}/tags", response_model=TransactionReadDetailed, status_code=201
)
def attach_tag(
    transaction_id: int,
    data: TransactionTagAttach,
    session: Session = Depends(get_session),
):
    transaction = session.get(Transaction, transaction_id)
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    tag = session.get(Tag, data.tag_id)
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    existing = session.get(TransactionTagLink, (transaction_id, data.tag_id))
    if existing:
        raise HTTPException(status_code=400, detail="Tag already attached")
    link = TransactionTagLink(
        transaction_id=transaction_id,
        tag_id=data.tag_id,
        importance_level=data.importance_level,
    )
    session.add(link)
    session.commit()
    session.refresh(transaction)
    return transaction


@router.get("/{transaction_id}/tags", response_model=list[TagLinkRead])
def list_transaction_tags(
    transaction_id: int, session: Session = Depends(get_session)
):
    transaction = session.get(Transaction, transaction_id)
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    links = session.exec(
        select(TransactionTagLink, Tag)
        .join(Tag, TransactionTagLink.tag_id == Tag.id)
        .where(TransactionTagLink.transaction_id == transaction_id)
    ).all()
    return [
        TagLinkRead(
            tag_id=tag.id, name=tag.name, importance_level=link.importance_level
        )
        for link, tag in links
    ]


@router.delete("/{transaction_id}/tags/{tag_id}")
def detach_tag(
    transaction_id: int, tag_id: int, session: Session = Depends(get_session)
):
    link = session.get(TransactionTagLink, (transaction_id, tag_id))
    if not link:
        raise HTTPException(status_code=404, detail="Link not found")
    session.delete(link)
    session.commit()
    return {"detached": {"transaction_id": transaction_id, "tag_id": tag_id}}
