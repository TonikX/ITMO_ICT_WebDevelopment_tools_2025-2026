from fastapi import FastAPI

from app.routers import auth, tags, tasks, users

app = FastAPI(title="Time manager")
app.include_router(auth.router, prefix="/auth")
app.include_router(users.router, prefix="/users")
app.include_router(tags.router, prefix="/tags")
app.include_router(tasks.router, prefix="/tasks")
