from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class Page(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    url: str
    title: Optional[str] = None
    created_at: str
