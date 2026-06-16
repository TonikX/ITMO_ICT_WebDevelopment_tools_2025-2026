from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime

class ParsedPage(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    url: str
    title: str
    content: str
    parsed_at: datetime = Field(default_factory=datetime.utcnow)