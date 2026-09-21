from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.api.deps import CurrentUser, DbSession
from app.api.routers.accounts import get_account_or_404
from app.api.routers.categories import get_category_or_404
from app.api.routers.labels import get_label_or_404
from app.models.transaction import Transaction, TransactionLabel
from app.schemas.transaction import TransactionCreate, TransactionDetail, TransactionUpdate

router = APIRouter(prefix="/transactions", tags=["transactions"])


def _detail_options():
    return (
        selectinload(Transaction.account),
        selectinload(Transaction.category),
        selectinload(Transaction.label_links).selectinload(TransactionLabel.label),
    )


def get_transaction_or_404(db: DbSession, transaction_id: int, owner_id: int) -> Transaction:
    transaction = db.scalar(
        select(Transaction)
        .options(*_detail_options())
        .where(Transaction.id == transaction_id, Transaction.owner_id == owner_id)
    )
    if transaction is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found")
    return transaction


def _validate_links(db: DbSession, owner_id: int, account_id: int, category_id: int | None) -> None:
    get_account_or_404(db, account_id, owner_id)
    if category_id is not None:
        get_category_or_404(db, category_id, owner_id)


def _validate_category_matches_transaction(
    db: DbSession,
    owner_id: int,
    category_id: int | None,
    transaction_type: str,
) -> None:
    if category_id is None:
        return
    category = get_category_or_404(db, category_id, owner_id)
    if category.type != transaction_type:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Category type must match transaction type",
        )


def _replace_labels(db: DbSession, transaction: Transaction, labels: list) -> None:
    transaction.label_links.clear()
    for item in labels:
        label = get_label_or_404(db, item.label_id, transaction.owner_id)
        transaction.label_links.append(
            TransactionLabel(
                label=label,
                confidence=item.confidence,
                note=item.note,
            )
        )


@router.post("", response_model=TransactionDetail, status_code=status.HTTP_201_CREATED)
def create_transaction(payload: TransactionCreate, db: DbSession, current_user: CurrentUser) -> Transaction:
    _validate_links(db, current_user.id, payload.account_id, payload.category_id)
    _validate_category_matches_transaction(db, current_user.id, payload.category_id, payload.type)
    data = payload.model_dump(exclude={"labels"})
    transaction = Transaction(owner_id=current_user.id, **data)
    _replace_labels(db, transaction, payload.labels)
    db.add(transaction)
    db.commit()
    return get_transaction_or_404(db, transaction.id, current_user.id)


@router.get("", response_model=list[TransactionDetail])
def list_transactions(db: DbSession, current_user: CurrentUser) -> list[Transaction]:
    return list(
        db.scalars(
            select(Transaction)
            .options(*_detail_options())
            .where(Transaction.owner_id == current_user.id)
            .order_by(Transaction.occurred_at.desc(), Transaction.id.desc())
        )
    )


@router.get("/{transaction_id}", response_model=TransactionDetail)
def read_transaction(transaction_id: int, db: DbSession, current_user: CurrentUser) -> Transaction:
    return get_transaction_or_404(db, transaction_id, current_user.id)


@router.patch("/{transaction_id}", response_model=TransactionDetail)
def update_transaction(
    transaction_id: int,
    payload: TransactionUpdate,
    db: DbSession,
    current_user: CurrentUser,
) -> Transaction:
    transaction = get_transaction_or_404(db, transaction_id, current_user.id)
    data = payload.model_dump(exclude_unset=True, exclude={"labels"})
    account_id = data.get("account_id", transaction.account_id)
    category_id = data.get("category_id", transaction.category_id)
    transaction_type = data.get("type", transaction.type)
    _validate_links(db, current_user.id, account_id, category_id)
    _validate_category_matches_transaction(db, current_user.id, category_id, transaction_type)
    for field, value in data.items():
        setattr(transaction, field, value)
    if payload.labels is not None:
        _replace_labels(db, transaction, payload.labels)
    db.commit()
    return get_transaction_or_404(db, transaction_id, current_user.id)


@router.delete("/{transaction_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_transaction(transaction_id: int, db: DbSession, current_user: CurrentUser) -> None:
    transaction = get_transaction_or_404(db, transaction_id, current_user.id)
    db.delete(transaction)
    db.commit()
