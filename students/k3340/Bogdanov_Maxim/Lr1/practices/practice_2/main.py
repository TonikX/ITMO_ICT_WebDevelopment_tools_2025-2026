from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import BigInteger, ForeignKey, String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship, sessionmaker

engine = create_engine("sqlite:///practice_2.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


class TransactionLabel(Base):
    __tablename__ = "transaction_labels"

    transaction_id: Mapped[int] = mapped_column(ForeignKey("transactions.id"), primary_key=True)
    label_id: Mapped[int] = mapped_column(ForeignKey("labels.id"), primary_key=True)
    confidence: Mapped[int] = mapped_column(default=100)


class Account(Base):
    __tablename__ = "accounts"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    transactions: Mapped[list["Transaction"]] = relationship(back_populates="account")


class Label(Base):
    __tablename__ = "labels"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(80))


class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(primary_key=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"))
    amount_kopecks: Mapped[int] = mapped_column(BigInteger)
    description: Mapped[str | None] = mapped_column(String(255))

    account: Mapped[Account] = relationship(back_populates="transactions")
    labels: Mapped[list[Label]] = relationship(secondary="transaction_labels")


app = FastAPI(title="Practice 1.2 ORM Finance API")


def get_session():
    with SessionLocal() as session:
        yield session


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(engine)


@app.post("/accounts")
def create_account(name: str, session: Session = Depends(get_session)) -> dict:
    account = Account(name=name)
    session.add(account)
    session.commit()
    session.refresh(account)
    return {"id": account.id, "name": account.name}


@app.post("/labels")
def create_label(name: str, session: Session = Depends(get_session)) -> dict:
    label = Label(name=name)
    session.add(label)
    session.commit()
    session.refresh(label)
    return {"id": label.id, "name": label.name}


@app.post("/transactions")
def create_transaction(
    account_id: int,
    amount_kopecks: int,
    description: str,
    label_id: int,
    session: Session = Depends(get_session),
) -> dict:
    account = session.get(Account, account_id)
    label = session.get(Label, label_id)
    if account is None or label is None:
        raise HTTPException(status_code=404, detail="Account or label not found")
    transaction = Transaction(account=account, amount_kopecks=amount_kopecks, description=description, labels=[label])
    session.add(transaction)
    session.commit()
    session.refresh(transaction)
    return {"id": transaction.id, "account": account.name, "labels": [label.name]}


@app.get("/transactions")
def list_transactions(session: Session = Depends(get_session)) -> list[dict]:
    transactions = session.scalars(select(Transaction)).all()
    return [
        {
            "id": transaction.id,
            "account": transaction.account.name,
            "amount_kopecks": transaction.amount_kopecks,
            "labels": [label.name for label in transaction.labels],
        }
        for transaction in transactions
    ]
