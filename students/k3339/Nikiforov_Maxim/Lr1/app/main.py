from fastapi import FastAPI

from app.api.routers.accounts import router as accounts_router
from app.api.routers.auth import router as auth_router
from app.api.routers.budgets import router as budgets_router
from app.api.routers.categories import router as categories_router
from app.api.routers.goals import router as goals_router
from app.api.routers.reports import router as reports_router
from app.api.routers.tags import router as tags_router
from app.api.routers.transactions import router as transactions_router
from app.api.routers.users import router as users_router
from app.core.config import get_settings
from app.models.registry import load_models

load_models()
settings = get_settings()
if not settings.jwt_secret:
    raise RuntimeError("JWT_SECRET environment variable is required to start the API")
app = FastAPI(title=settings.app_name, version="1.0.0")

for router in (
    auth_router,
    users_router,
    accounts_router,
    categories_router,
    tags_router,
    transactions_router,
    budgets_router,
    goals_router,
    reports_router,
):
    app.include_router(router, prefix="/api/v1")


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok"}
