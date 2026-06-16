from datetime import datetime, timezone
from typing import Optional

from sqlmodel import Field, SQLModel


class ParsedPage(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    url: str = Field(index=True)
    title: str
    parsed_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
