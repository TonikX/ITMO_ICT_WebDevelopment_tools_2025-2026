from fastapi import APIRouter

from app.api.routes import auth, interests, parser, trips, users

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(interests.router)
api_router.include_router(trips.router)
api_router.include_router(parser.router)
