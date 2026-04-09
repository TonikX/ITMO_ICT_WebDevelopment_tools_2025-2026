from enum import Enum
from typing import Optional

from pydantic import ConfigDict
from sqlmodel import Field, Relationship, SQLModel


class RaceType(str, Enum):
    director = "director"
    worker = "worker"
    junior = "junior"


class SkillWarriorLink(SQLModel, table=True):
    __tablename__ = "skill_warrior_link"
    warrior_id: int = Field(foreign_key="warrior.id", primary_key=True)
    skill_id: int = Field(foreign_key="skill.id", primary_key=True)
    level: Optional[int] = None


class ProfessionDefault(SQLModel):
    title: str
    description: str


class Profession(ProfessionDefault, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    warriors_prof: list["Warrior"] = Relationship(back_populates="profession")


class SkillDefault(SQLModel):
    name: str
    description: str


class Skill(SkillDefault, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    warriors: list["Warrior"] = Relationship(back_populates="skills", link_model=SkillWarriorLink)


class WarriorDefault(SQLModel):
    race: RaceType
    name: str
    level: int
    profession_id: Optional[int] = Field(default=None, foreign_key="profession.id")


class Warrior(WarriorDefault, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    profession: Optional[Profession] = Relationship(back_populates="warriors_prof")
    skills: list[Skill] = Relationship(back_populates="warriors", link_model=SkillWarriorLink)


class WarriorCreate(SQLModel):
    race: RaceType
    name: str
    level: int
    profession_id: Optional[int] = None
    skill_ids: list[int] = Field(default_factory=list)


class WarriorPatch(SQLModel):
    race: Optional[RaceType] = None
    name: Optional[str] = None
    level: Optional[int] = None
    profession_id: Optional[int] = None
    skill_ids: Optional[list[int]] = None


class WarriorResponse(WarriorDefault):
    model_config = ConfigDict(from_attributes=True)
    id: int
    profession: Optional[Profession] = None
    skills: list[Skill] = Field(default_factory=list)


class ProfessionPatch(SQLModel):
    title: Optional[str] = None
    description: Optional[str] = None


class SkillPatch(SQLModel):
    name: Optional[str] = None
    description: Optional[str] = None
