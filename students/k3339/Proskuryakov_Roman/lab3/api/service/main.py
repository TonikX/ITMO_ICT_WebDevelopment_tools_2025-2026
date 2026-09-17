from app.main import app

from .router import router

app.include_router(router)

__all__ = ["app"]
