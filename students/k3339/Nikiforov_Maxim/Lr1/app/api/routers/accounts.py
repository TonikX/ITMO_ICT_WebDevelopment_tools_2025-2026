from decimal import Decimal

from fastapi import APIRouter, Response, status
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.api.dependencies import CurrentUser, DbSession
from app.models.account import Account
from app.schemas.account import AccountCreate, AccountDetail, AccountRead, AccountUpdate
from app.services.balance import ensure_non_negative_balances, lock_owned_accounts
from app.services.common import apply_changes, get_owned_or_404

router = APIRouter(prefix="/accounts", tags=["accounts"])


@router.post("", response_model=AccountRead, status_code=status.HTTP_201_CREATED)
def create_account(payload: AccountCreate, current_user: CurrentUser, db: DbSession) -> Account:
    account = Account(user_id=current_user.id, **payload.model_dump())
    account.currency = account.currency.upper()
    db.add(account)
    db.commit()
    db.refresh(account)
    return account


@router.get("", response_model=list[AccountRead])
def list_accounts(current_user: CurrentUser, db: DbSession) -> list[Account]:
    return list(db.scalars(select(Account).where(Account.user_id == current_user.id).order_by(Account.id)))


@router.get("/{account_id}", response_model=AccountDetail)
def get_account(account_id: int, current_user: CurrentUser, db: DbSession) -> Account:
    statement = (
        select(Account)
        .where(Account.id == account_id, Account.user_id == current_user.id)
        .options(selectinload(Account.transactions))
    )
    account = db.scalar(statement)
    if account is None:
        return get_owned_or_404(db, Account, account_id, current_user.id)
    return account


@router.patch("/{account_id}", response_model=AccountRead)
def update_account(payload: AccountUpdate, account_id: int, current_user: CurrentUser, db: DbSession) -> Account:
    account = lock_owned_accounts(db, [account_id], current_user.id)[account_id]
    changes = payload.model_dump(exclude_unset=True)
    if "currency" in changes:
        changes["currency"] = str(changes["currency"]).upper()
    if "initial_balance" in changes:
        new_initial_balance = Decimal(changes["initial_balance"])
        ensure_non_negative_balances(
            db,
            {account_id: account},
            {account_id: new_initial_balance - Decimal(account.initial_balance)},
        )
    apply_changes(account, changes)
    db.commit()
    db.refresh(account)
    return account


@router.delete("/{account_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_account(account_id: int, current_user: CurrentUser, db: DbSession) -> Response:
    db.delete(get_owned_or_404(db, Account, account_id, current_user.id))
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
