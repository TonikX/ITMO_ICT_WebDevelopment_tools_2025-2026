from sqlmodel import SQLModel, Field, Relationship
from typing import List, Optional, TYPE_CHECKING
# Импортируем модель связи
from .users import TeamUserLink

if TYPE_CHECKING:
    from .users import User
    from .hackathons import Submission

class TeamBase(SQLModel):
    name: str = Field(unique=True, index=True)
    description: Optional[str] = None

class Team(TeamBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    
    # link_model=TeamUserLink (тоже без кавычек)
    members: List["User"] = Relationship(back_populates="teams", link_model=TeamUserLink)
    submissions: List["Submission"] = Relationship(back_populates="team")

class TeamCreate(TeamBase):
    pass

class TeamRead(TeamBase):
    id: int