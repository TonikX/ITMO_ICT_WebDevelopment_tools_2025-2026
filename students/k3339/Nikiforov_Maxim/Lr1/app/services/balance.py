from collections.abc import Iterable
from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from app.models.account import Account
from app.models.transaction import Transaction


def transaction_effect(kind: str, amount: Decimal) -> Decimal:
    """Return how a transaction changes an account balance."""
    return amount if kind == "income" else -amount


def lock_owned_accounts(db: Session, account_ids: Iterable[int], user_id: int) -> dict[int, Account]:
    """Lock accounts so two simultaneous requests cannot spend the same balance."""
    ids = sorted(set(account_ids))
    accounts = list(
        db.scalars(
            select(Account)
            .where(Account.id.in_(ids), Account.user_id == user_id)
            .order_by(Account.id)
            .with_for_update()
        )
    )
    if len(accounts) != len(ids):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
    return {account.id: account for account in accounts}


def account_balance(db: Session, account: Account) -> Decimal:
    transaction_total = db.scalar(
        select(
            func.coalesce(
                func.sum(
                    case(
                        (Transaction.kind == "income", Transaction.amount),
                        else_=-Transaction.amount,
                    )
                ),
                0,
            )
        ).where(Transaction.account_id == account.id)
    )
    return Decimal(account.initial_balance) + Decimal(transaction_total or 0)


def ensure_non_negative_balances(
    db: Session,
    accounts: dict[int, Account],
    adjustments: dict[int, Decimal],
) -> None:
    for account_id, adjustment in adjustments.items():
        resulting_balance = account_balance(db, accounts[account_id]) + adjustment
        if resulting_balance < 0:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Insufficient funds: account {account_id} balance would become negative",
            )
