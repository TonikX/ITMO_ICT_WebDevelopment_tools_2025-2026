from sqlalchemy import Column, Integer, String

from app.database import Base


class ParsedPage(Base):

    __tablename__ = "parsed_pages"

    id = Column(Integer, primary_key=True, index=True)

    url = Column(String)

    title = Column(String)