from fastapi import FastAPI

from time_manager.presentation.exception_handlers import register_exception_handlers
from time_manager.presentation.routes import auth, health, projects, tags, tasks, time_entries


def create_app() -> FastAPI:
    app = FastAPI(title="Time Manager API", version="0.1.0")
    register_exception_handlers(app)
    app.include_router(health.router)
    app.include_router(auth.router)
    app.include_router(projects.router)
    app.include_router(tasks.router)
    app.include_router(tags.router)
    app.include_router(time_entries.router)
    return app


app = create_app()
