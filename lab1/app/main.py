from fastapi import FastAPI

from app.routers import (
    auth,
    messages,
    participants,
    routes,
    tags,
    trips,
    users,
)

app = FastAPI(title="TravelMates API", version="1.0.0")

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(trips.router)
app.include_router(participants.router)
app.include_router(routes.router)
app.include_router(messages.router)
app.include_router(tags.router)


@app.get("/", tags=["health"])
def root() -> dict[str, str]:
    return {"status": "ok", "service": "TravelMates API"}
