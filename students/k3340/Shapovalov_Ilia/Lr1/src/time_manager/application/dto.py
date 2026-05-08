from dataclasses import dataclass
from datetime import date

from time_manager.domain.enums import Priority, TaskStatus


@dataclass(frozen=True)
class RegisterUserCommand:
    email: str
    full_name: str
    password: str


@dataclass(frozen=True)
class LoginCommand:
    email: str
    password: str


@dataclass(frozen=True)
class ChangePasswordCommand:
    old_password: str
    new_password: str


@dataclass(frozen=True)
class ProjectCreateCommand:
    title: str
    description: str | None


@dataclass(frozen=True)
class ProjectUpdateCommand:
    title: str | None = None
    description: str | None = None


@dataclass(frozen=True)
class TaskCreateCommand:
    project_id: int
    title: str
    description: str | None
    deadline: date | None
    priority: Priority
    status: TaskStatus


@dataclass(frozen=True)
class TaskUpdateCommand:
    title: str | None = None
    description: str | None = None
    deadline: date | None = None
    priority: Priority | None = None
    status: TaskStatus | None = None


@dataclass(frozen=True)
class TagCreateCommand:
    name: str
    color: str


@dataclass(frozen=True)
class TaskTagCommand:
    tag_id: int
    note: str | None


@dataclass(frozen=True)
class TimeEntryCreateCommand:
    task_id: int
    minutes_spent: int
    work_date: date
    comment: str | None


@dataclass(frozen=True)
class TimeEntryUpdateCommand:
    minutes_spent: int | None = None
    work_date: date | None = None
    comment: str | None = None
