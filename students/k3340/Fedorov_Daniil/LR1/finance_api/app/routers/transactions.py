from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from starlette.status import HTTP_400_BAD_REQUEST

from app.auth_utils import get_current_user
from app.connection import get_session
from app.models import (
    Category,
    Tag,
    Transaction,
    TransactionCreate,
    TransactionRead,
    TransactionTagLink,
    TransactionTagLinkCreate,
    TransactionTagLinkRead,
    TransactionUpdate,
    User,
)

router = APIRouter(prefix="/transactions", tags=["Transactions"])

@router.post('/', response_model=TransactionRead)
def create_transaction(
        transaction_data: TransactionCreate,
        session: Session = Depends(get_session),
        current_user: User = Depends(get_current_user),
):
    category = session.get(Category, transaction_data.category_id)
    if category is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")

    if category.type != transaction_data.type:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Transaction type and category type must be the same")

    transaction = Transaction.model_validate(transaction_data, update={"user_id": current_user.id})

    session.add(transaction)
    session.commit()
    session.refresh(transaction)
    return transaction

@router.get('/', response_model=list[TransactionRead])
def get_transactions(
        session: Session = Depends(get_session),
        current_user: User = Depends(get_current_user),
):
    transactions = session.exec(select(Transaction).where(Transaction.user_id == current_user.id)).all()

    return transactions

@router.get('/{transaction_id}', response_model=TransactionRead)
def get_transaction(
        transaction_id: int,
        session: Session = Depends(get_session),
        current_user: User = Depends(get_current_user)
):
    transaction = session.get(Transaction, transaction_id)
    if transaction is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found")

    if transaction.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have access to this transaction")

    return transaction

@router.patch('/{transaction_id}', response_model=TransactionRead)
def update_transaction(
        transaction_id: int,
        transaction_data: TransactionUpdate,
        session: Session = Depends(get_session),
        current_user: User = Depends(get_current_user),
):
    transaction = session.get(Transaction, transaction_id)
    if transaction is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found")
    if transaction.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have access to this transaction")

    transaction_dict = transaction_data.model_dump(exclude_unset=True)

    new_category_id = transaction_dict.get("category_id", transaction.category_id)
    new_type = transaction_dict.get("type", transaction.type)

    category = session.get(Category, new_category_id)

    if category is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")

    if category.type != new_type:
        raise HTTPException(status_code=HTTP_400_BAD_REQUEST, detail="Transaction type and category type must be the same")

    for key, value in transaction_dict.items():
        setattr(transaction, key, value)

    session.add(transaction)
    session.commit()
    session.refresh(transaction)
    return transaction


@router.delete('/{transaction_id}')
def delete_transaction(
    transaction_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    transaction = session.get(Transaction, transaction_id)
    if transaction is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found")

    if transaction.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have access to this transaction")

    links = session.exec(select(TransactionTagLink).where(TransactionTagLink.transaction_id == transaction_id)).all()

    for link in links:
        session.delete(link)

    session.delete(transaction)
    session.commit()

    return {"message": "Transaction deleted successfully"}


@router.post('/{transaction_id}/tags', response_model=TransactionTagLinkRead)
def add_tag_to_transaction(
    transaction_id: int,
    link_data: TransactionTagLinkCreate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    transaction = session.get(Transaction, transaction_id)
    if transaction is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found")
    if transaction.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have access to this transaction")

    tag = session.get(Tag, link_data.tag_id)
    if tag is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tag not found")

    existing_link = session.exec(
        select(TransactionTagLink).where(
            TransactionTagLink.transaction_id == transaction_id,
            TransactionTagLink.tag_id == link_data.tag_id,
        )
    ).first()
    if existing_link:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="This tag is already added to the transaction")

    link = TransactionTagLink(transaction_id=transaction_id, tag_id=link_data.tag_id, comment=link_data.comment)

    session.add(link)
    session.commit()
    session.refresh(link)
    return link

@router.delete('/{transaction_id}/tags/{tag_id}')
def remove_tag_from_transaction(
    transaction_id: int,
    tag_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    transaction = session.get(Transaction, transaction_id)
    if transaction is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found")
    if transaction.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have access to this transaction")

    link = session.exec(
        select(TransactionTagLink).where(
            TransactionTagLink.transaction_id == transaction_id,
            TransactionTagLink.tag_id == tag_id,
        )
    ).first()
    if link is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tag link not found")

    session.delete(link)
    session.commit()
    return {"message": "Tag removed from transaction successfully"}
