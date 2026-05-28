from fastapi import APIRouter, Depends
from sqlmodel import Session, select

from app.auth_utils import get_current_user
from app.connection import get_session
from app.models import Budget, Category, Transaction, User

router = APIRouter(prefix="/reports", tags=["Reports"])

@router.get("/summary") #Здесь считается общий доход, расход, баланс
def get_summary(
    month: str | None = None,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    transactions = session.exec(select(Transaction).where(Transaction.user_id == current_user.id)).all()
    if month is not None:
        transactions = [transaction for transaction in transactions if transaction.date.strftime("%Y-%m") == month]

    total_income = 0
    total_expense = 0

    for transaction in transactions:
        if transaction.type == "income":
            total_income += transaction.amount
        elif transaction.type == "expense":
            total_expense += transaction.amount

    balance = total_income - total_expense

    return {
        "month": month,
        "total_income": total_income,
        "total_expense": total_expense,
        "balance": balance,
    }

@router.get("/by_category")#Расходы по категориям
def get_expenses_by_category(
    month: str | None = None,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    transactions = session.exec(
        select(Transaction).where(
            Transaction.user_id == current_user.id,
            Transaction.type == "expense",
        )
    ).all()
    if month is not None:
        transactions = [transaction for transaction in transactions if transaction.date.strftime("%Y-%m") == month]

    result = {}

    for transaction in transactions:
        category = session.get(Category, transaction.category_id)

        if category is None:
            continue

        if category.name not in result:
            result[category.name] = 0

        result[category.name] += transaction.amount

    return [
        {
            "category": category_name,
            "total_expense": total_expense,
        }
        for category_name, total_expense in result.items()
    ]

@router.get("/budget_status")#Проверка превышения бюджета
def get_budget_status(
    month: str,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    budgets = session.exec(
        select(Budget).where(
            Budget.user_id == current_user.id,
            Budget.month == month,
        )
    ).all()

    result = []

    for budget in budgets:
        category = session.get(Category, budget.category_id)

        if category is None:
            continue

        transactions = session.exec(
            select(Transaction).where(
                Transaction.user_id == current_user.id,
                Transaction.category_id == budget.category_id,
                Transaction.type == "expense",
            )
        ).all()

        transactions = [
            transaction for transaction in transactions
            if transaction.date.strftime("%Y-%m") == month
        ]

        spent = 0

        for transaction in transactions:
            spent += transaction.amount

        is_exceeded = spent > budget.amount_limit

        if is_exceeded:
            message = "Budget exceeded"
        else:
            message = "Budget is OK"

        result.append(
            {
                "category": category.name,
                "month": month,
                "budget_limit": budget.amount_limit,
                "spent": spent,
                "remaining": budget.amount_limit - spent,
                "is_exceeded": is_exceeded,
                "message": message,
            }
        )
    return result

