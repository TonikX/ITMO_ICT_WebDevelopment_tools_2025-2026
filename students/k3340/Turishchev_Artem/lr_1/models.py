from datetime import datetime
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


class RegistrationStatus(str, Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"


class UserBase(SQLModel):
    full_name: str
    email: str = Field(unique=True, index=True)
    phone: Optional[str] = None
    role: UserRole


class User(UserBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    password_hash: str
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)

    organized_hackathons: List["Hackathon"] = Relationship(back_populates="organizer")
    registrations: List["ParticipantRegistration"] = Relationship(back_populates="user")
    team_links: List["TeamMember"] = Relationship(back_populates="user")
    submissions: List["Submission"] = Relationship(back_populates="uploaded_by")
    evaluations: List["Evaluation"] = Relationship(back_populates="judge")


class UserCreate(UserBase):
    password: str


class UserUpdate(SQLModel):
    full_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    role: Optional[UserRole] = None
    is_active: Optional[bool] = None


class UserRead(UserBase):
    id: int
    is_active: bool
    created_at: datetime


class UserLogin(SQLModel):
    email: str
    password: str


class TokenResponse(SQLModel):
    access_token: str
    token_type: str = "bearer"


class ChangePassword(SQLModel):
    old_password: str
    new_password: str


class HackathonBase(SQLModel):
    title: str
    description: str
    status: HackathonStatus = HackathonStatus.planned
    start_date: str
    end_date: str
    organizer_id: Optional[int] = Field(default=None, foreign_key="user.id")


class Hackathon(HackathonBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    organizer: Optional[User] = Relationship(back_populates="organized_hackathons")
    registrations: List["ParticipantRegistration"] = Relationship(back_populates="hackathon")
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
    created_at: datetime


class ParticipantRegistrationBase(SQLModel):
    user_id: int = Field(foreign_key="user.id")
    hackathon_id: int = Field(foreign_key="hackathon.id")
    status: RegistrationStatus = RegistrationStatus.pending
    skills: str
    about: Optional[str] = None


class ParticipantRegistration(ParticipantRegistrationBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    registered_at: datetime = Field(default_factory=datetime.utcnow)
    confirmed_at: Optional[datetime] = None

    user: Optional[User] = Relationship(back_populates="registrations")
    hackathon: Optional[Hackathon] = Relationship(back_populates="registrations")


class ParticipantRegistrationCreate(SQLModel):
    skills: str
    about: Optional[str] = None


class ParticipantRegistrationRead(ParticipantRegistrationBase):
    id: int
    registered_at: datetime
    confirmed_at: Optional[datetime] = None


class ParticipantRegistrationReadWithUser(ParticipantRegistrationRead):
    user: Optional[UserRead] = None


class TaskBase(SQLModel):
    title: str
    description: str
    requirements: str
    evaluation_criteria: str
    hackathon_id: Optional[int] = Field(default=None, foreign_key="hackathon.id")


class Task(TaskBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    hackathon: Optional[Hackathon] = Relationship(back_populates="tasks")
    submissions: List["Submission"] = Relationship(back_populates="task")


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
    created_at: datetime


class TeamBase(SQLModel):
    name: str
    description: Optional[str] = None
    hackathon_id: Optional[int] = Field(default=None, foreign_key="hackathon.id")


class Team(TeamBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    hackathon: Optional[Hackathon] = Relationship(back_populates="teams")
    members: List["TeamMember"] = Relationship(back_populates="team")
    submissions: List["Submission"] = Relationship(back_populates="team")


class TeamCreate(SQLModel):
    name: str
    description: Optional[str] = None


class TeamUpdate(SQLModel):
    name: Optional[str] = None
    description: Optional[str] = None


class TeamRead(TeamBase):
    id: int
    created_at: datetime


class TeamMemberBase(SQLModel):
    user_id: int = Field(foreign_key="user.id", primary_key=True)
    team_id: int = Field(foreign_key="team.id", primary_key=True)
    member_role: str


class TeamMember(TeamMemberBase, table=True):
    joined_at: datetime = Field(default_factory=datetime.utcnow)

    user: Optional[User] = Relationship(back_populates="team_links")
    team: Optional[Team] = Relationship(back_populates="members")


class TeamMemberCreate(SQLModel):
    user_id: int
    member_role: str


class TeamMemberUpdate(SQLModel):
    member_role: Optional[str] = None


class TeamMemberRead(TeamMemberBase):
    joined_at: datetime


class TeamMemberReadWithUser(TeamMemberRead):
    user: Optional[UserRead] = None


class TeamMemberReadWithTeam(TeamMemberRead):
    team: Optional[TeamRead] = None


class TeamReadWithMembers(TeamRead):
    members: List[TeamMemberReadWithUser] = Field(default_factory=list)


class UserReadWithTeams(UserRead):
    team_links: List[TeamMemberReadWithTeam] = Field(default_factory=list)


class SubmissionBase(SQLModel):
    team_id: int = Field(foreign_key="team.id")
    task_id: int = Field(foreign_key="task.id")
    uploaded_by_id: int = Field(foreign_key="user.id")
    title: str
    description: Optional[str] = None
    repository_url: Optional[str] = None
    demo_url: Optional[str] = None


class Submission(SubmissionBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    team: Optional[Team] = Relationship(back_populates="submissions")
    task: Optional[Task] = Relationship(back_populates="submissions")
    uploaded_by: Optional[User] = Relationship(back_populates="submissions")
    evaluations: List["Evaluation"] = Relationship(back_populates="submission")


class SubmissionCreate(SQLModel):
    team_id: int
    title: str
    description: Optional[str] = None
    repository_url: Optional[str] = None
    demo_url: Optional[str] = None


class SubmissionUpdate(SQLModel):
    title: Optional[str] = None
    description: Optional[str] = None
    repository_url: Optional[str] = None
    demo_url: Optional[str] = None


class SubmissionRead(SubmissionBase):
    id: int
    created_at: datetime


class EvaluationBase(SQLModel):
    submission_id: int = Field(foreign_key="submission.id")
    judge_id: int = Field(foreign_key="user.id")
    score: int = Field(ge=0, le=100)
    comment: Optional[str] = None


class Evaluation(EvaluationBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    submission: Optional[Submission] = Relationship(back_populates="evaluations")
    judge: Optional[User] = Relationship(back_populates="evaluations")


class EvaluationCreate(SQLModel):
    score: int = Field(ge=0, le=100)
    comment: Optional[str] = None


class EvaluationUpdate(SQLModel):
    score: Optional[int] = Field(default=None, ge=0, le=100)
    comment: Optional[str] = None


class EvaluationRead(EvaluationBase):
    id: int
    created_at: datetime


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


class SubmissionReadWithRelations(SubmissionRead):
    team: Optional[TeamRead] = None
    task: Optional[TaskRead] = None
    uploaded_by: Optional[UserRead] = None
    evaluations: List[EvaluationRead] = Field(default_factory=list)


class HackathonReadWithRelations(HackathonRead):
    organizer: Optional[UserRead] = None
    registrations: List[ParticipantRegistrationReadWithUser] = Field(default_factory=list)
    tasks: List[TaskRead] = Field(default_factory=list)
    teams: List[TeamReadWithMembers] = Field(default_factory=list)


class MessageResponse(SQLModel):
    status: int
    message: str
