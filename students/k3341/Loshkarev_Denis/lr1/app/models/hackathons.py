from sqlmodel import SQLModel, Field, Relationship
from typing import List, Optional, TYPE_CHECKING
from datetime import datetime

if TYPE_CHECKING:
    from .teams import Team

class HackathonBase(SQLModel):
    title: str = Field(index=True)
    description: str
    start_date: datetime = Field(default_factory=datetime.utcnow)
    end_date: datetime
    is_active: bool = Field(default=True)

class Hackathon(HackathonBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    
    # One-to-Many: У одного хакатона много задач
    tasks: List["Task"] = Relationship(back_populates="hackathon")

class TaskBase(SQLModel):
    title: str
    description: str
    criteria: str  # Критерии оценки
    
class Task(TaskBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    
    hackathon_id: int = Field(foreign_key="hackathon.id")
    hackathon: Hackathon = Relationship(back_populates="tasks")
    
    # One-to-Many: На одну задачу может быть много решений от разных команд
    submissions: List["Submission"] = Relationship(back_populates="task")

class SubmissionBase(SQLModel):
    project_url: str  # Ссылка на GitHub/прототип
    comment: Optional[str] = None

class Submission(SubmissionBase, table=True):
    """Сущность для оценки работ участников"""
    id: Optional[int] = Field(default=None, primary_key=True)
    submitted_at: datetime = Field(default_factory=datetime.utcnow)
    
    team_id: int = Field(foreign_key="team.id")
    task_id: int = Field(foreign_key="task.id")
    
    team: "Team" = Relationship(back_populates="submissions")
    task: Task = Relationship(back_populates="submissions")

# --- Pydantic модели для API ---

class HackathonCreate(HackathonBase):
    pass

class HackathonRead(HackathonBase):
    id: int

class TaskCreate(TaskBase):
    hackathon_id: int

class TaskRead(TaskBase):
    id: int
    hackathon_id: int

class SubmissionCreate(SubmissionBase):
    team_id: int
    task_id: int

class SubmissionRead(SubmissionBase):
    id: int
    submitted_at: datetime
    team_id: int
    task_id: int

# Схемы для отображения вложенных объектов (требование лабы)
class TaskRead(TaskBase):
    id: int

class HackathonReadWithTasks(HackathonBase):
    id: int
    tasks: list[TaskRead] = []