from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.api.deps import CurrentUser, DbSession
from app.api.utils import commit_or_409
from app.models.account import Account
from app.schemas.account import AccountCreate, AccountRead, AccountUpdate

router = APIRouter(prefix="/accounts", tags=["accounts"])


def get_account_or_404(db: DbSession, account_id: int, owner_id: int) -> Account:
    account = db.scalar(select(Account).where(Account.id == account_id, Account.owner_id == owner_id))
    if account is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
    return account


@router.post("", response_model=AccountRead, status_code=status.HTTP_201_CREATED)
def create_account(payload: AccountCreate, db: DbSession, current_user: CurrentUser) -> Account:
    existing = db.scalar(
        select(Account).where(Account.owner_id == current_user.id, Account.name == payload.name)
    )
    if existing is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Account name already exists")
    account = Account(owner_id=current_user.id, **payload.model_dump())
    db.add(account)
    commit_or_409(db, "Account name already exists")
    db.refresh(account)
    return account


@router.get("", response_model=list[AccountRead])
def list_accounts(db: DbSession, current_user: CurrentUser) -> list[Account]:
    return list(db.scalars(select(Account).where(Account.owner_id == current_user.id).order_by(Account.id)))


@router.get("/{account_id}", response_model=AccountRead)
def read_account(account_id: int, db: DbSession, current_user: CurrentUser) -> Account:
    return get_account_or_404(db, account_id, current_user.id)


@router.patch("/{account_id}", response_model=AccountRead)
def update_account(
    account_id: int,
    payload: AccountUpdate,
    db: DbSession,
    current_user: CurrentUser,
) -> Account:
    account = get_account_or_404(db, account_id, current_user.id)
    if payload.name is not None:
        existing = db.scalar(
            select(Account).where(
                Account.owner_id == current_user.id,
                Account.name == payload.name,
                Account.id != account_id,
            )
        )
        if existing is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Account name already exists")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(account, field, value)
    commit_or_409(db, "Account name already exists")
    db.refresh(account)
    return account


@router.delete("/{account_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_account(account_id: int, db: DbSession, current_user: CurrentUser) -> None:
    account = get_account_or_404(db, account_id, current_user.id)
    db.delete(account)
    db.commit()
