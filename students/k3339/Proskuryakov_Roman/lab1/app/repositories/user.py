from sqlalchemy import select

from ..core.security import hash_password
from ..models import User
from ..schemas.user import UserCreate
from .base import BaseRepository


class UserRepository(BaseRepository[User]):
    model = User

    async def get_by_username(self, username: str) -> User | None:
        return await self.session.scalar(select(User).where(User.username == username))

    async def get_by_email(self, email: str) -> User | None:
        return await self.session.scalar(select(User).where(User.email == email))

    async def register(self, data: UserCreate) -> User:
        return await self.create(
            username=data.username, email=data.email, hashed_password=hash_password(data.password)
        )

    async def set_password(self, user: User, new_password: str) -> User:
        return await self.update(user, hashed_password=hash_password(new_password))
