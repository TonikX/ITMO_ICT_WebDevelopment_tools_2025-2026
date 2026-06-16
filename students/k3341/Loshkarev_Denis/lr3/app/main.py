from fastapi import FastAPI
from app.api.auth import router as auth_router
from app.api.hackathons import router as hackathon_router
from app.api.teams import router as team_router
from app.api.parser import router as parser_router

app = FastAPI(title="Hackathon System API")

app.include_router(auth_router)
app.include_router(hackathon_router)
app.include_router(team_router)
app.include_router(parser_router)

@app.get("/")
async def root():
    return {"message": "Welcome to Hackathon API", "docs": "/docs"}