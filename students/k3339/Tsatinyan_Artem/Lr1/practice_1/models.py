from enum import Enum
from typing import List

from pydantic import BaseModel, Field
from typing_extensions import TypedDict


class BookCondition(str, Enum):
    excellent = "excellent"
    good = "good"
    acceptable = "acceptable"


class Owner(BaseModel):
    id: int
    name: str
    city: str
    email: str


class Genre(BaseModel):
    id: int
    name: str
    description: str


class Book(BaseModel):
    id: int
    title: str
    author: str
    condition: BookCondition
    owner: Owner
    genres: List[Genre] = Field(default_factory=list)


class BookCreateResponse(TypedDict):
    status: int
    data: Book


class OwnerCreateResponse(TypedDict):
    status: int
    data: Owner
