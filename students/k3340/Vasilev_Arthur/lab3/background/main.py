from app.main import app
from background.router import router

app.include_router(router, prefix="/api")
