from datetime import datetime
from typing import List, Optional

from sqlmodel import Field, SQLModel


class ParsedPage(SQLModel, table=True):
    __tablename__ = "parsed_pages"

    id: Optional[int] = Field(default=None, primary_key=True)
    url: str = Field(index=True)
    title: str
    parser_type: str = Field(index=True)
    parsed_at: datetime = Field(default_factory=datetime.utcnow)


class ParsedPageRead(SQLModel):
    id: Optional[int] = None
    url: str
    title: Optional[str] = None
    parser_type: str
    parsed_at: Optional[datetime] = None
    error: Optional[str] = None


class ParseUrlsRequest(SQLModel):
    urls: List[str]


class ParseRunResponse(SQLModel):
    parser_type: str
    elapsed_seconds: float
    results: List[ParsedPageRead]
