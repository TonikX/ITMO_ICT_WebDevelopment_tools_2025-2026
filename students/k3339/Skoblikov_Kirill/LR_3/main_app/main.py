import authx
import uvicorn
from authx import AuthXConfig
from fastapi import FastAPI, Depends, HTTPException, Response
from typing import List, TypedDict
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlmodel import SQLModel
from connection import get_session, engine
from models import User, UserDefault, Category, CategoryDefault, Account, Budget, BudgetDefault, Transaction, \
    TransactionDefault, AccountDefault, UserCreate, UserRead, ResetPassword, UserLogin, BudgetRead, CategoryRead, \
    TransactionRead
from auth import verif_password, create_access_token, get_current_user, hash_password

app = FastAPI()
config = AuthXConfig()
security = authx.AuthX(config=config)


@app.on_event("startup")
def on_startup():
    SQLModel.metadata.create_all(engine)


@app.post("/register", tags=["Registration"])
def user_reg(user: UserCreate, session=Depends(get_session)):
    if session.exec(select(User).where(User.email == user.email)).first():
        raise HTTPException(status_code=400, detail="Пользователь с такой почтой уже зарегистрирован")

    new_user = User(
        full_name=user.full_name,
        age=user.age,
        email=user.email,
        login=user.login,
        hash_password=hash_password(user.password)
    )
    session.add(new_user)
    session.commit()
    session.refresh(new_user)

    return {"status": 200, "data": new_user}


@app.post("/login", tags=["Auth"])
def user_login(user_log: UserLogin, response: Response, session=Depends(get_session)):
    user = session.scalars(select(User).where(User.login == user_log.login)).first()
    if not user or not verif_password(user_log.password, user.hash_password):
        raise HTTPException(status_code=400, detail="Неправильный логин или пароль")

    access_token = create_access_token(user.login)
    response.set_cookie("token", access_token)
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/users/me", tags=["Users"], response_model=UserRead)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user


@app.patch("/users/me/password", tags=["Users"])
def change_password(pass_data: ResetPassword, cur_user: User = Depends(get_current_user), session=Depends(get_session)):
    if not verif_password(pass_data.old, cur_user.hash_password):
        raise HTTPException(status_code=400, detail="Пароли не совпадают")

    cur_user.hash_password = hash_password(pass_data.new)
    session.add(cur_user)
    session.commit()
    return {"status": "success"}


@app.get("/users", tags=["Users"], response_model=List[UserRead])
def users_list(session=Depends(get_session)) -> List[User]:
    statement = select(User).options(
        selectinload(User.budgets),
        selectinload(User.accounts)
    )
    return session.exec(statement).scalars().all()


@app.get("/users/{user_login}", tags=["Users"], response_model=UserRead)
def user_get(user_login: str, session=Depends(get_session)) -> User:
    statement = select(User).where(User.login == user_login).options(
        selectinload(User.budgets).selectinload(Budget.transactions).selectinload(Transaction.category),
        selectinload(User.accounts)
    )
    return session.exec(statement).scalars().first()


@app.get("/user_accounts/{user_login}", tags=["Users"])
def get_user_accounts(user_login: str, session=Depends(get_session)):
    user = session.exec(select(User).where(User.login == user_login)).first()
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь с таким логином не существует")

    accounts = session.exec(select(Account).where(Account.user_login == user_login)).scalars().all()

    return accounts


@app.get("/user_budgets/{user_login}", tags=["Users"])
def get_user_budgets(user_login: str, session=Depends(get_session)):
    user = session.exec(select(User).where(User.login == user_login)).first()
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь с таким логином не существует")

    budgets = session.exec(select(Budget).where(Budget.user_login == user_login)).scalars().all()

    return budgets


@app.post("/users", tags=["Users"])
def user_create(user: UserDefault, session=Depends(get_session)) -> TypedDict('Response', {"status": int, "data": User}):
    db_user = User.model_validate(user)
    session.add(db_user)
    session.commit()
    session.refresh(db_user)

    return {"status": 200, "data": db_user}


@app.patch("/users/{user_login}", tags=["Users"])
def user_update(user_login: str, user: UserDefault, session=Depends(get_session)) -> UserDefault:
    db_user = session.get(User, user_login)
    if not db_user:
        raise HTTPException(status_code=404, detail="Пользователь с таким логином не существует")

    user_data = user.model_dump(exclude_unset=True)
    for key, value in user_data.items():
        setattr(db_user, key, value)

    session.add(db_user)
    session.commit()
    session.refresh(db_user)

    return db_user


@app.delete("/users/{user_login}", tags=["Users"])
def user_delete(user_login: str, session=Depends(get_session)):
    user = session.get(User, user_login)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь с таким логином не существует")

    session.delete(user)
    session.commit()

    return {"Success": True}


@app.get("/categories", tags=["Categories"], response_model=List[CategoryRead])
def categories_list(session=Depends(get_session)) -> List[Category]:
    statement = select(Category).options(
        selectinload(Category.transactions)
    )
    return session.exec(statement).scalars().all()


@app.get("/categories/{category_id}", tags=["Categories"], response_model=CategoryRead)
def category_get(category_id: int, session=Depends(get_session)) -> Category:
    statement = select(Category).where(Category.id == category_id).options(
        selectinload(Category.transactions)
    )
    return session.exec(statement).scalars().first()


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


@app.get("/budgets", tags=["Budgets"], response_model=List[BudgetRead])
def budgets_list(session=Depends(get_session)) -> List[Budget]:
    statement = select(Budget).options(
        selectinload(Budget.transactions)
    )
    return session.exec(statement).scalars().all()


@app.get("/budgets/{budget_id}", tags=["Budgets"], response_model=BudgetRead)
def budget_get(budget_id: int, session=Depends(get_session)) -> Budget:
    statement = select(Budget).where(Budget.id == budget_id).options(
        selectinload(Budget.transactions)
    )
    return session.exec(statement).scalars().first()


@app.get("/budget_transactions/{budget_id}", tags=["Budgets"])
def get_budget_transactions(budget_id: int, session=Depends(get_session)):
    budget = session.get(Budget, budget_id)
    if not budget:
        raise HTTPException(status_code=404, detail="Бюджета с таким id не существует")

    transactions = session.exec(select(Transaction).where(Transaction.budget_id == budget_id)).scalars().all()

    return transactions


@app.post("/budgets", tags=["Budgets"])
def budget_create(budget: BudgetDefault, user: User = Depends(get_current_user), session=Depends(get_session)) \
        -> TypedDict('Response', {"status": int, "data": Budget}):
    db_budget = Budget(**budget.model_dump(), user_login=user.login)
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


@app.get("/transactions", tags=["Transactions"], response_model=List[TransactionRead])
def transactions_list(session=Depends(get_session)) -> List[Transaction]:
    statement = select(Transaction).options(
        selectinload(Transaction.category),
        selectinload(Transaction.budget)
    )
    return session.exec(statement).scalars().all()


@app.get("/transactions/{transaction_id}", tags=["Transactions"], response_model=TransactionRead)
def transaction_get(transaction_id: int, session=Depends(get_session)) -> Transaction:
    statement = select(Transaction).where(Transaction.id == transaction_id).options(
        selectinload(Transaction.category),
        selectinload(Transaction.budget)
    )
    return session.exec(statement).scalars().first()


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
def account_create(account: AccountDefault, user: User = Depends(get_current_user), session=Depends(get_session)) \
        -> TypedDict('Response', {"status": int, "data": Account}):
    db_account = Account(**account.model_dump(), user_login=user.login)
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


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0")