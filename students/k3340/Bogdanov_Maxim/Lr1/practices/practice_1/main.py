from datetime import UTC, datetime
from typing_extensions import TypedDict

from fastapi import FastAPI, HTTPException

from models import Account, Label, Transaction

app = FastAPI(title="Practice 1.1 Finance API")

temp_db = [
    {
        "id": 1,
        "account": {"id": 1, "name": "Main card", "currency": "RUB"},
        "type": "expense",
        "amount_kopecks": 52_000,
        "occurred_at": datetime(2026, 9, 20, 9, 0, tzinfo=UTC),
        "description": "Breakfast",
        "labels": [{"id": 1, "name": "food"}],
    }
]


@app.get("/transactions", response_model=list[Transaction])
def list_transactions() -> list[dict]:
    return temp_db


@app.get("/transactions/{transaction_id}", response_model=Transaction)
def read_transaction(transaction_id: int) -> dict:
    for transaction in temp_db:
        if transaction["id"] == transaction_id:
            return transaction
    raise HTTPException(status_code=404, detail="Transaction not found")


@app.post("/transactions", response_model=TypedDict("TransactionCreated", {"status": int, "data": Transaction}))
def create_transaction(transaction: Transaction) -> dict:
    temp_db.append(transaction.model_dump())
    return {"status": 201, "data": transaction}


@app.put("/transactions/{transaction_id}", response_model=Transaction)
def update_transaction(transaction_id: int, transaction: Transaction) -> Transaction:
    for index, existing in enumerate(temp_db):
        if existing["id"] == transaction_id:
            temp_db[index] = transaction.model_dump()
            return transaction
    raise HTTPException(status_code=404, detail="Transaction not found")


@app.delete("/transactions/{transaction_id}")
def delete_transaction(transaction_id: int) -> dict[str, bool]:
    for index, transaction in enumerate(temp_db):
        if transaction["id"] == transaction_id:
            temp_db.pop(index)
            return {"ok": True}
    raise HTTPException(status_code=404, detail="Transaction not found")


@app.get("/accounts", response_model=list[Account])
def list_accounts() -> list[Account]:
    accounts = {item["account"]["id"]: item["account"] for item in temp_db}
    return [Account.model_validate(account) for account in accounts.values()]


@app.get("/labels", response_model=list[Label])
def list_labels() -> list[Label]:
    labels = {label["id"]: label for item in temp_db for label in item["labels"]}
    return [Label.model_validate(label) for label in labels.values()]
