from enum import Enum
from typing import List, Optional

from sqlmodel import Field, Relationship, SQLModel


class UserRole(str, Enum):
    organizer = "organizer"
    participant = "participant"


class HackathonStatus(str, Enum):
    planned = "planned"
    registration_open = "registration_open"
    in_progress = "in_progress"
    finished = "finished"


class UserBase(SQLModel):
    full_name: str
    email: str = Field(unique=True)
    phone: Optional[str] = None
    role: UserRole


class User(UserBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    organized_hackathons: List["Hackathon"] = Relationship(back_populates="organizer")
    team_links: List["TeamMember"] = Relationship(back_populates="user")


class UserCreate(UserBase):
    pass


class UserUpdate(SQLModel):
    full_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    role: Optional[UserRole] = None


class UserRead(UserBase):
    id: int


class HackathonBase(SQLModel):
    title: str
    description: str
    status: HackathonStatus = HackathonStatus.planned
    start_date: str
    end_date: str
    organizer_id: Optional[int] = Field(default=None, foreign_key="user.id")


class Hackathon(HackathonBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    organizer: Optional[User] = Relationship(back_populates="organized_hackathons")
    tasks: List["Task"] = Relationship(back_populates="hackathon")
    teams: List["Team"] = Relationship(back_populates="hackathon")


class HackathonCreate(HackathonBase):
    pass


class HackathonUpdate(SQLModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[HackathonStatus] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    organizer_id: Optional[int] = None


class HackathonRead(HackathonBase):
    id: int


class TaskBase(SQLModel):
    title: str
    description: str
    requirements: str
    evaluation_criteria: str
    hackathon_id: Optional[int] = Field(default=None, foreign_key="hackathon.id")


class Task(TaskBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    hackathon: Optional[Hackathon] = Relationship(back_populates="tasks")


class TaskCreate(SQLModel):
    title: str
    description: str
    requirements: str
    evaluation_criteria: str


class TaskUpdate(SQLModel):
    title: Optional[str] = None
    description: Optional[str] = None
    requirements: Optional[str] = None
    evaluation_criteria: Optional[str] = None


class TaskRead(TaskBase):
    id: int


class TeamBase(SQLModel):
    name: str
    description: Optional[str] = None
    hackathon_id: Optional[int] = Field(default=None, foreign_key="hackathon.id")


class Team(TeamBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    hackathon: Optional[Hackathon] = Relationship(back_populates="teams")
    members: List["TeamMember"] = Relationship(back_populates="team")


class TeamCreate(SQLModel):
    name: str
    description: Optional[str] = None


class TeamUpdate(SQLModel):
    name: Optional[str] = None
    description: Optional[str] = None


class TeamRead(TeamBase):
    id: int


class TeamMemberBase(SQLModel):
    user_id: int = Field(foreign_key="user.id", primary_key=True)
    team_id: int = Field(foreign_key="team.id", primary_key=True)
    member_role: str


class TeamMember(TeamMemberBase, table=True):
    user: Optional[User] = Relationship(back_populates="team_links")
    team: Optional[Team] = Relationship(back_populates="members")


class TeamMemberCreate(SQLModel):
    user_id: int
    member_role: str


class TeamMemberUpdate(SQLModel):
    member_role: Optional[str] = None


class TeamMemberRead(TeamMemberBase):
    pass


class TeamMemberReadWithUser(TeamMemberRead):
    user: Optional[UserRead] = None


class TeamMemberReadWithTeam(TeamMemberRead):
    team: Optional[TeamRead] = None


class TeamReadWithMembers(TeamRead):
    members: List[TeamMemberReadWithUser] = Field(default_factory=list)


class UserReadWithTeams(UserRead):
    team_links: List[TeamMemberReadWithTeam] = Field(default_factory=list)


class HackathonReadWithRelations(HackathonRead):
    organizer: Optional[UserRead] = None
    tasks: List[TaskRead] = Field(default_factory=list)
    teams: List[TeamReadWithMembers] = Field(default_factory=list)


class MessageResponse(SQLModel):
    status: int
    message: str
