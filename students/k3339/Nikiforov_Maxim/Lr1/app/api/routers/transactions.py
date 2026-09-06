from decimal import Decimal

from fastapi import APIRouter, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import joinedload, selectinload

from app.api.dependencies import CurrentUser, DbSession
from app.models.account import Account
from app.models.category import Category
from app.models.tag import Tag, TransactionTag
from app.models.transaction import Transaction
from app.schemas.transaction import TransactionCreate, TransactionRead, TransactionUpdate
from app.services.balance import ensure_non_negative_balances, lock_owned_accounts, transaction_effect
from app.services.common import apply_changes, get_owned_or_404

router = APIRouter(prefix="/transactions", tags=["transactions"])


def validate_relations(
    db: DbSession,
    user_id: int,
    category_id: int,
    tag_ids: list[int],
) -> None:
    get_owned_or_404(db, Category, category_id, user_id)
    if len(tag_ids) != len(set(tag_ids)):
        raise HTTPException(status_code=422, detail="Each tag can be attached only once")
    for tag_id in tag_ids:
        get_owned_or_404(db, Tag, tag_id, user_id)


def transaction_statement(user_id: int):
    return (
        select(Transaction)
        .where(Transaction.user_id == user_id)
        .options(
            joinedload(Transaction.account),
            joinedload(Transaction.category),
            selectinload(Transaction.tag_links).joinedload(TransactionTag.tag),
        )
    )


@router.post("", response_model=TransactionRead, status_code=status.HTTP_201_CREATED)
def create_transaction(payload: TransactionCreate, current_user: CurrentUser, db: DbSession) -> Transaction:
    tag_ids = [link.tag_id for link in payload.tags]
    validate_relations(db, current_user.id, payload.category_id, tag_ids)
    accounts = lock_owned_accounts(db, [payload.account_id], current_user.id)
    ensure_non_negative_balances(
        db,
        accounts,
        {payload.account_id: transaction_effect(payload.kind, payload.amount)},
    )
    values = payload.model_dump(exclude={"tags"})
    item = Transaction(user_id=current_user.id, **values)
    item.tag_links = [TransactionTag(tag_id=link.tag_id, note=link.note) for link in payload.tags]
    db.add(item)
    db.commit()
    return db.scalar(transaction_statement(current_user.id).where(Transaction.id == item.id))  # type: ignore[return-value]


@router.get("", response_model=list[TransactionRead])
def list_transactions(
    current_user: CurrentUser,
    db: DbSession,
    account_id: int | None = None,
    category_id: int | None = None,
) -> list[Transaction]:
    statement = transaction_statement(current_user.id)
    if account_id is not None:
        statement = statement.where(Transaction.account_id == account_id)
    if category_id is not None:
        statement = statement.where(Transaction.category_id == category_id)
    return list(db.scalars(statement.order_by(Transaction.occurred_on.desc(), Transaction.id.desc())))


@router.get("/{transaction_id}", response_model=TransactionRead)
def get_transaction(transaction_id: int, current_user: CurrentUser, db: DbSession) -> Transaction:
    item = db.scalar(transaction_statement(current_user.id).where(Transaction.id == transaction_id))
    if item is None:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return item


@router.patch("/{transaction_id}", response_model=TransactionRead)
def update_transaction(
    payload: TransactionUpdate,
    transaction_id: int,
    current_user: CurrentUser,
    db: DbSession,
) -> Transaction:
    item = db.scalar(
        select(Transaction)
        .where(Transaction.id == transaction_id, Transaction.user_id == current_user.id)
        .with_for_update()
    )
    if item is None:
        raise HTTPException(status_code=404, detail="Transaction not found")
    changes = payload.model_dump(exclude_unset=True)
    tag_data = changes.pop("tags", None)
    account_id = int(changes.get("account_id", item.account_id))
    category_id = int(changes.get("category_id", item.category_id))
    kind = str(changes.get("kind", item.kind))
    amount = Decimal(changes.get("amount", item.amount))
    tag_ids = [int(link["tag_id"]) for link in tag_data] if tag_data is not None else [link.tag_id for link in item.tag_links]
    validate_relations(db, current_user.id, category_id, tag_ids)
    accounts = lock_owned_accounts(db, [item.account_id, account_id], current_user.id)
    adjustments: dict[int, Decimal] = {
        item.account_id: -transaction_effect(item.kind, Decimal(item.amount)),
    }
    adjustments[account_id] = adjustments.get(account_id, Decimal("0")) + transaction_effect(kind, amount)
    ensure_non_negative_balances(db, accounts, adjustments)
    apply_changes(item, changes)
    if tag_data is not None:
        item.tag_links.clear()
        db.flush()
        item.tag_links.extend(TransactionTag(tag_id=link["tag_id"], note=link.get("note")) for link in tag_data)
    db.commit()
    return db.scalar(transaction_statement(current_user.id).where(Transaction.id == item.id))  # type: ignore[return-value]


@router.delete("/{transaction_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_transaction(transaction_id: int, current_user: CurrentUser, db: DbSession) -> Response:
    item = db.scalar(
        select(Transaction)
        .where(Transaction.id == transaction_id, Transaction.user_id == current_user.id)
        .with_for_update()
    )
    if item is None:
        raise HTTPException(status_code=404, detail="Transaction not found")
    accounts = lock_owned_accounts(db, [item.account_id], current_user.id)
    ensure_non_negative_balances(
        db,
        accounts,
        {item.account_id: -transaction_effect(item.kind, Decimal(item.amount))},
    )
    db.delete(item)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
