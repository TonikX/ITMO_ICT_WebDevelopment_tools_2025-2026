from fastapi import APIRouter, status

from ...schemas.transaction import TransactionCreate, TransactionRead, TransactionUpdate
from ..deps import CurrentUserDep, PageDep, TransactionDep, TransactionsDep

router = APIRouter(prefix="/transactions", tags=["Transactions"])


@router.get("", response_model=list[TransactionRead])
async def list_transactions(
    transactions: TransactionsDep, page: PageDep, user: CurrentUserDep
) -> list[TransactionRead]:
    """Отдаём транзакции вместе с вложенными категорией и тегами."""
    return await transactions.list(offset=page.offset, limit=page.limit, user_id=user.id)


@router.get("/{item_id}", response_model=TransactionRead)
async def read_transaction(transaction: TransactionDep) -> TransactionRead:
    return transaction


@router.post("", response_model=TransactionRead, status_code=status.HTTP_201_CREATED)
async def create_transaction(
    data: TransactionCreate, transactions: TransactionsDep, user: CurrentUserDep
) -> TransactionRead:
    return await transactions.create_for_user(data, user.id)


@router.patch("/{item_id}", response_model=TransactionRead)
async def update_transaction(
    data: TransactionUpdate, transaction: TransactionDep, transactions: TransactionsDep
) -> TransactionRead:
    return await transactions.apply_update(transaction, data)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_transaction(transaction: TransactionDep, transactions: TransactionsDep) -> None:
    await transactions.delete(transaction)
