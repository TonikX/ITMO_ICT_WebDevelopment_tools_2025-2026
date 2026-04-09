from enum import Enum
from typing import List

from pydantic import BaseModel, Field
from typing_extensions import NotRequired, TypedDict


class RaceType(str, Enum):
    director = "director"
    worker = "worker"
    junior = "junior"


class Skill(BaseModel):
    id: int
    name: str
    description: str


class Profession(BaseModel):
    id: int
    title: str
    description: str


class Warrior(BaseModel):
    id: int
    race: RaceType
    name: str
    level: int
    profession: Profession
    skills: List[Skill] = Field(default_factory=list)


class WarriorCreate(TypedDict):
    id: int
    race: str
    name: str
    level: int
    profession: dict
    skills: NotRequired[List[dict]]


class ProfessionCreate(TypedDict):
    id: int
    title: str
    description: str
