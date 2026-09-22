from fastapi import APIRouter

from . import auth, budgets, categories, goals, tags, transactions, users

api_router = APIRouter()

for module in (auth, users, categories, tags, transactions, budgets, goals):
    api_router.include_router(module.router)

__all__ = ["api_router"]
