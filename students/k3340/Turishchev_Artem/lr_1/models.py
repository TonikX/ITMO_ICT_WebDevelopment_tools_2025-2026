from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, EmailStr, Field


class UserRole(str, Enum):
    organizer = "organizer"
    participant = "participant"


class HackathonStatus(str, Enum):
    planned = "planned"
    registration_open = "registration_open"
    in_progress = "in_progress"
    finished = "finished"


class Organizer(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    phone: Optional[str] = None
    role: UserRole = UserRole.organizer


class Task(BaseModel):
    id: int
    title: str
    description: str
    requirements: str
    evaluation_criteria: str


class Hackathon(BaseModel):
    id: int
    title: str
    description: str
    status: HackathonStatus
    start_date: str
    end_date: str
    organizer: Organizer
    tasks: List[Task] = Field(default_factory=list)


class MessageResponse(BaseModel):
    status: int
    message: str


class HackathonResponse(BaseModel):
    status: int
    data: Hackathon


class OrganizerResponse(BaseModel):
    status: int
    data: Organizer


class TaskResponse(BaseModel):
    status: int
    data: Task
