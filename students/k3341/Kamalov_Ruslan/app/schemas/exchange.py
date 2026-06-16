from pydantic import BaseModel

from app.models.exchange import ExchangeStatus
from app.schemas.book import BookRead
from app.schemas.user import UserRead


class ExchangeCreate(BaseModel):
    book_id: int
    message: str = ""


class ExchangeUpdate(BaseModel):
    status: ExchangeStatus


class ExchangeRead(BaseModel):
    id: int
    message: str
    status: ExchangeStatus
    requester: UserRead
    book: BookRead
