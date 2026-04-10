from fastapi import FastAPI, Depends, HTTPException
from typing import List, TypedDict
from sqlalchemy import select
from connection import init_db, get_session
from models import User, UserDefault, Category, CategoryDefault, Account, Budget, BudgetDefault, Transaction, \
    TransactionDefault, AccountDefault

app = FastAPI()


@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/users", tags=["Users"])
def users_list(session=Depends(get_session)) -> List[User]:
    return session.exec(select(User)).scalars().all()


@app.get("/users/{user_id}", tags=["Users"])
def user_get(user_id: int, session=Depends(get_session)) -> User:
    return session.exec(select(User).where(User.id == user_id)).scalars().first()


@app.get("/user_accounts/{user_id}", tags=["Users"])
def get_user_accounts(user_id: int, session=Depends(get_session)):
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь с таким id не существует")

    accounts = session.exec(select(Account).where(Account.user_id == user_id)).scalars().all()

    return accounts


@app.get("/user_budgets/{user_id}", tags=["Users"])
def get_user_budgets(user_id: int, session=Depends(get_session)):
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь с таким id не существует")

    budgets = session.exec(select(Budget).where(Budget.user_id == user_id)).scalars().all()

    return budgets


@app.post("/users", tags=["Users"])
def user_create(user: UserDefault, session=Depends(get_session)) -> TypedDict('Response', {"status": int, "data": User}):
    db_user = User.model_validate(user)
    session.add(db_user)
    session.commit()
    session.refresh(db_user)

    return {"status": 200, "data": db_user}


@app.patch("/users/{user_id}", tags=["Users"])
def user_update(user_id: int, user: UserDefault, session=Depends(get_session)) -> UserDefault:
    db_user = session.get(User, user_id)
    if not db_user:
        raise HTTPException(status_code=404, detail="Пользователь с таким id не существует")

    user_data = user.model_dump(exclude_unset=True)
    for key, value in user_data.items():
        setattr(db_user, key, value)

    session.add(db_user)
    session.commit()
    session.refresh(db_user)

    return db_user


@app.delete("/users/{user_id}", tags=["Users"])
def user_delete(user_id: int, session=Depends(get_session)):
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь с таким id не существует")

    session.delete(user)
    session.commit()

    return {"Success": True}


@app.get("/categories", tags=["Categories"])
def categories_list(session=Depends(get_session)) -> List[Category]:
    return session.exec(select(Category)).scalars().all()


@app.get("/categories/{category_id}", tags=["Categories"])
def category_get(category_id: int, session=Depends(get_session)) -> Category:
    return session.exec(select(Category).where(Category.id == category_id)).scalars().first()


@app.post("/categories", tags=["Categories"])
def category_create(category: CategoryDefault, session=Depends(get_session)) -> TypedDict('Response',
                                                                                    {"status": int, "data": Category}):
    db_category = Category.model_validate(category)
    session.add(db_category)
    session.commit()
    session.refresh(db_category)

    return {"status": 200, "data": db_category}


@app.patch("/categories/{category_id}", tags=["Categories"])
def category_update(category_id: int, category: CategoryDefault, session=Depends(get_session)) -> CategoryDefault:
    db_category = session.get(Category, category_id)
    if not db_category:
        raise HTTPException(status_code=404, detail="Категории с таким id не существует")

    category_data = category.model_dump(exclude_unset=True)
    for key, value in category_data.items():
        setattr(db_category, key, value)

    session.add(db_category)
    session.commit()
    session.refresh(db_category)

    return db_category


@app.delete("/categories/{category_id}", tags=["Categories"])
def category_delete(category_id: int, session=Depends(get_session)):
    category = session.get(Category, category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Категории с таким id не существует")

    session.delete(category)
    session.commit()

    return {"Success": True}


@app.get("/budgets", tags=["Budgets"])
def budgets_list(session=Depends(get_session)) -> List[Budget]:
    return session.exec(select(Budget)).scalars().all()


@app.get("/budgets/{budget_id}", tags=["Budgets"])
def budget_get(budget_id: int, session=Depends(get_session)) -> Budget:
    return session.exec(select(Budget).where(Budget.id == budget_id)).scalars().first()


@app.get("/budget_transactions/{budget_id}", tags=["Budgets"])
def get_budget_transactions(budget_id: int, session=Depends(get_session)):
    budget = session.get(Budget, budget_id)
    if not budget:
        raise HTTPException(status_code=404, detail="Бюджета с таким id не существует")

    transactions = session.exec(select(Transaction).where(Transaction.budget_id == budget_id)).scalars().all()

    return transactions


@app.post("/budgets", tags=["Budgets"])
def budget_create(budget: BudgetDefault, session=Depends(get_session)) -> TypedDict('Response',
                                                                                    {"status": int, "data": Budget}):
    db_budget = Budget.model_validate(budget)
    session.add(db_budget)
    session.commit()
    session.refresh(db_budget)

    return {"status": 200, "data": db_budget}


@app.patch("/budgets/{budget_id}", tags=["Budgets"])
def budget_update(budget_id: int, budget: BudgetDefault, session=Depends(get_session)) -> BudgetDefault:
    db_budget = session.get(Budget, budget_id)
    if not db_budget:
        raise HTTPException(status_code=404, detail="Бюджета с таким id не существует")

    budget_data = budget.model_dump(exclude_unset=True)
    for key, value in budget_data.items():
        setattr(db_budget, key, value)

    session.add(db_budget)
    session.commit()
    session.refresh(db_budget)

    return db_budget


@app.delete("/budgets/{budget_id}", tags=["Budgets"])
def budget_delete(budget_id: int, session=Depends(get_session)):
    budget = session.get(Budget, budget_id)
    if not budget:
        raise HTTPException(status_code=404, detail="Бюджета с таким id не существует")

    session.delete(budget)
    session.commit()

    return {"Success": True}


@app.get("/transactions", tags=["Transactions"])
def transactions_list(session=Depends(get_session)) -> List[Transaction]:
    return session.exec(select(Transaction)).scalars().all()


@app.get("/transactions/{transaction_id}", tags=["Transactions"])
def transaction_get(transaction_id: int, session=Depends(get_session)) -> Transaction:
    return session.exec(select(Transaction).where(Transaction.id == transaction_id)).scalars().first()


@app.post("/transactions", tags=["Transactions"])
def transaction_create(transaction: TransactionDefault, session=Depends(get_session)) -> TypedDict('Response',
                                                                                {"status": int, "data": Transaction}):
    db_transaction = Transaction.model_validate(transaction)
    session.add(db_transaction)
    session.commit()
    session.refresh(db_transaction)

    return {"status": 200, "data": db_transaction}


@app.patch("/transactions/{transaction_id}", tags=["Transactions"])
def transaction_update(transaction_id: int, transaction: TransactionDefault, session=Depends(get_session)) -> \
        TransactionDefault:
    db_transaction = session.get(Transaction, transaction_id)
    if not db_transaction:
        raise HTTPException(status_code=404, detail="Транзакции с таким id не существует")

    transaction_data = transaction.model_dump(exclude_unset=True)
    for key, value in transaction_data.items():
        setattr(db_transaction, key, value)

    session.add(db_transaction)
    session.commit()
    session.refresh(db_transaction)

    return db_transaction


@app.delete("/transactions/{transaction_id}", tags=["Transactions"])
def transaction_delete(transaction_id: int, session=Depends(get_session)):
    transaction = session.get(Transaction, transaction_id)
    if not transaction:
        raise HTTPException(status_code=404, detail="Транзакции с таким id не существует")

    session.delete(transaction)
    session.commit()

    return {"Success": True}


@app.get("/accounts", tags=["Accounts"])
def accounts_list(session=Depends(get_session)) -> List[Account]:
    return session.exec(select(Account)).scalars().all()


@app.get("/accounts/{account_id}", tags=["Accounts"])
def account_get(account_id: int, session=Depends(get_session)) -> Account:
    return session.exec(select(Account).where(Account.id == account_id)).scalars().first()


@app.post("/accounts", tags=["Accounts"])
def account_create(account: AccountDefault, session=Depends(get_session)) -> TypedDict('Response',
                                                                                    {"status": int, "data": Account}):
    db_account = Account.model_validate(account)
    session.add(db_account)
    session.commit()
    session.refresh(db_account)

    return {"status": 200, "data": db_account}


@app.patch("/accounts/{account_id}", tags=["Accounts"])
def account_update(account_id: int, account: AccountDefault, session=Depends(get_session)) -> AccountDefault:
    db_account = session.get(Account, account_id)
    if not db_account:
        raise HTTPException(status_code=404, detail="Счета с таким id не существует")

    account_data = account.model_dump(exclude_unset=True)
    for key, value in account_data.items():
        setattr(db_account, key, value)

    session.add(db_account)
    session.commit()
    session.refresh(db_account)

    return db_account


@app.delete("/accounts/{account_id}", tags=["Accounts"])
def account_delete(account_id: int, session=Depends(get_session)):
    account = session.get(Account, account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Счета с таким id не существует")

    session.delete(account)
    session.commit()

    return {"Success": True}
