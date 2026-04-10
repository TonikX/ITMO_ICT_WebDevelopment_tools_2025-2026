from fastapi import FastAPI
from typing import List, TypedDict
from models import Budget

app = FastAPI()


@app.get("/budget_list")
def budgets_list() -> List[Budget]:
    return temp_bd


@app.get("/budget/{budget_id}")
def budget_list(budget_id: int) -> List[Budget]:
    return [budget for budget in temp_bd if budget.get("id") == budget_id]


@app.post("/budget")
def budgets_list(budget: dict) -> TypedDict('Response', {"status": int, "data": Budget}):
    temp_bd.append(budget)
    return {"status": 200, "data": budget}


@app.delete("/budget/delete{budget_id}")
def budget_delete(budget_id: int) -> TypedDict('Response', {"status": int, "message": str}):
    for i, budget in enumerate(temp_bd):
        if budget.get("id") == budget_id:
            temp_bd.pop(i)
            break
    return {"status": 201, "message": "deleted"}


@app.put("/budget{budget_id}")
def budget_update(budget_id: int, budget: dict) -> List[Budget]:
    for i, bud in enumerate(temp_bd):
        if bud.get("id") == budget_id:
            temp_bd[i] = budget
    return temp_bd


temp_bd: List[dict] = [
    {
        "id": 1,
        "name": "Месячный бюджет",
        "start_limit": 50000,
        "cur_limit": 47500,
        "start": "2026-04-08",
        "end": "2026-05-08",
        "description": "Общий бюджет на месяц",
        "transactions": [
            {
                "id": 1,
                "date": "2026-04-09",
                "name": "Яндекс плюс",
                "amount": 499,
                "description": "Оплата месячной подписки",
                "category": {
                    "id": 1,
                    "title": "Подписки",
                    "description": "В этой категории находятся товары, которые требуют ежемесячной оплаты"
                }
            },
            {
                "id": 2,
                "date": "2026-04-10",
                "name": "Пятерочка",
                "amount": 2001,
                "description": "Оплата продуктов питания",
                "category": {
                    "id": 2,
                    "title": "Продукты",
                    "description": "В этой категории находятся товары питания"
                }
            }
        ]
    },
    {
        "id": 2,
        "name": "Бюджет на сладости",
        "start_limit": 5000,
        "cur_limit": 4000,
        "start": "2026-04-08",
        "end": "2026-05-08",
        "description": "Месячный бюджет на сладости",
        "transactions": [
            {
                "id": 1,
                "date": "2026-04-10",
                "name": "Пятерочка",
                "amount": 1000,
                "description": "Оплата сладостей",
                "category": {
                    "id": 2,
                    "title": "Продукты",
                    "description": "В этой категории находятся товары питания"
                }
            }
        ],
    }
]
