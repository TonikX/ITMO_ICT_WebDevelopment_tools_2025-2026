from fastapi import FastAPI

from app.api.routers import accounts, auth, budgets, categories, goals, labels, parser, transactions, users
from app.core.config import settings


app = FastAPI(title=settings.app_name, version=settings.app_version)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(accounts.router)
app.include_router(categories.router)
app.include_router(labels.router)
app.include_router(parser.router)
app.include_router(transactions.router)
app.include_router(budgets.router)
app.include_router(goals.router)


@app.get("/health", tags=["health"])
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}
