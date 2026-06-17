from fastapi import FastAPI, HTTPException

from models import Category, Tag, Transaction, TransactionType

app = FastAPI(title="Personal Finance Service — Practice 1.1")

# Временная БД в памяти
transactions: list[dict] = [
    {
        "id": 1,
        "title": "Зарплата",
        "amount": 100000.0,
        "transaction_type": TransactionType.income,
        "category": {"id": 1, "title": "Доходы"},
        "tags": [{"id": 1, "name": "работа"}],
    },
    {
        "id": 2,
        "title": "Продукты",
        "amount": 3500.0,
        "transaction_type": TransactionType.expense,
        "category": {"id": 2, "title": "Еда"},
        "tags": [{"id": 2, "name": "супермаркет"}],
    },
    {
        "id": 3,
        "title": "Кафе",
        "amount": 1200.0,
        "transaction_type": TransactionType.expense,
        "category": {"id": 3, "title": "Развлечения"},
        "tags": [{"id": 3, "name": "отдых"}, {"id": 2, "name": "супермаркет"}],
    },
]


def _find_index(transaction_id: int) -> int:
    for index, item in enumerate(transactions):
        if item["id"] == transaction_id:
            return index
    raise HTTPException(status_code=404, detail="Transaction not found")


@app.get("/transactions", response_model=list[Transaction])
def list_transactions() -> list[dict]:
    return transactions


@app.get("/transaction/{transaction_id}", response_model=Transaction)
def get_transaction(transaction_id: int) -> dict:
    return transactions[_find_index(transaction_id)]


@app.post("/transaction", response_model=Transaction, status_code=201)
def create_transaction(transaction: Transaction) -> dict:
    if any(item["id"] == transaction.id for item in transactions):
        raise HTTPException(status_code=400, detail="Transaction id already exists")
    data = transaction.model_dump()
    transactions.append(data)
    return data


@app.put("/transaction/{transaction_id}", response_model=Transaction)
def update_transaction(transaction_id: int, transaction: Transaction) -> dict:
    index = _find_index(transaction_id)
    data = transaction.model_dump()
    transactions[index] = data
    return data


@app.delete("/transaction/{transaction_id}")
def delete_transaction(transaction_id: int) -> dict:
    index = _find_index(transaction_id)
    removed = transactions.pop(index)
    return {"deleted": removed["id"]}
