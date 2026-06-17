from fastapi import Depends, FastAPI, HTTPException
from sqlmodel import Session, select

from database.connection import get_session, init_db
from models import (
    Category,
    CategoryCreate,
    CategoryRead,
    Tag,
    TagCreate,
    TagRead,
    Transaction,
    TransactionCreate,
    TransactionRead,
    TransactionReadDetailed,
)

app = FastAPI(title="Personal Finance Service — Practice 1.2")


@app.on_event("startup")
def on_startup() -> None:
    init_db()


# ------------------------- Category CRUD -------------------------
@app.get("/categories", response_model=list[CategoryRead])
def list_categories(session: Session = Depends(get_session)):
    return session.exec(select(Category)).all()


@app.get("/categories/{category_id}", response_model=CategoryRead)
def get_category(category_id: int, session: Session = Depends(get_session)):
    category = session.get(Category, category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return category


@app.post("/categories", response_model=CategoryRead, status_code=201)
def create_category(data: CategoryCreate, session: Session = Depends(get_session)):
    category = Category.model_validate(data)
    session.add(category)
    session.commit()
    session.refresh(category)
    return category


@app.put("/categories/{category_id}", response_model=CategoryRead)
def update_category(
    category_id: int, data: CategoryCreate, session: Session = Depends(get_session)
):
    category = session.get(Category, category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(category, key, value)
    session.add(category)
    session.commit()
    session.refresh(category)
    return category


@app.delete("/categories/{category_id}")
def delete_category(category_id: int, session: Session = Depends(get_session)):
    category = session.get(Category, category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    session.delete(category)
    session.commit()
    return {"deleted": category_id}


# ------------------------- Tag CRUD -------------------------
@app.get("/tags", response_model=list[TagRead])
def list_tags(session: Session = Depends(get_session)):
    return session.exec(select(Tag)).all()


@app.get("/tags/{tag_id}", response_model=TagRead)
def get_tag(tag_id: int, session: Session = Depends(get_session)):
    tag = session.get(Tag, tag_id)
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    return tag


@app.post("/tags", response_model=TagRead, status_code=201)
def create_tag(data: TagCreate, session: Session = Depends(get_session)):
    tag = Tag.model_validate(data)
    session.add(tag)
    session.commit()
    session.refresh(tag)
    return tag


@app.put("/tags/{tag_id}", response_model=TagRead)
def update_tag(tag_id: int, data: TagCreate, session: Session = Depends(get_session)):
    tag = session.get(Tag, tag_id)
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(tag, key, value)
    session.add(tag)
    session.commit()
    session.refresh(tag)
    return tag


@app.delete("/tags/{tag_id}")
def delete_tag(tag_id: int, session: Session = Depends(get_session)):
    tag = session.get(Tag, tag_id)
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    session.delete(tag)
    session.commit()
    return {"deleted": tag_id}


# ------------------------- Transaction CRUD -------------------------
@app.get("/transactions", response_model=list[TransactionRead])
def list_transactions(session: Session = Depends(get_session)):
    return session.exec(select(Transaction)).all()


@app.get("/transactions/{transaction_id}", response_model=TransactionReadDetailed)
def get_transaction(transaction_id: int, session: Session = Depends(get_session)):
    transaction = session.get(Transaction, transaction_id)
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return transaction


@app.post("/transactions", response_model=TransactionRead, status_code=201)
def create_transaction(
    data: TransactionCreate, session: Session = Depends(get_session)
):
    transaction = Transaction.model_validate(data)
    session.add(transaction)
    session.commit()
    session.refresh(transaction)
    return transaction


@app.put("/transactions/{transaction_id}", response_model=TransactionRead)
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


@app.delete("/transactions/{transaction_id}")
def delete_transaction(transaction_id: int, session: Session = Depends(get_session)):
    transaction = session.get(Transaction, transaction_id)
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    session.delete(transaction)
    session.commit()
    return {"deleted": transaction_id}
