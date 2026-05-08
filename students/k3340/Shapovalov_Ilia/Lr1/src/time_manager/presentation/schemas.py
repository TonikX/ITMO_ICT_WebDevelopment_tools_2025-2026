from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from time_manager.domain.enums import Priority, TaskStatus


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserCreateSchema(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=255)
    password: str = Field(min_length=8, max_length=128)


class UserLoginSchema(BaseModel):
    email: EmailStr
    password: str


class PasswordChangeSchema(BaseModel):
    old_password: str
    new_password: str = Field(min_length=8, max_length=128)


class UserReadSchema(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ProjectCreateSchema(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    description: str | None = None


class ProjectUpdateSchema(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=150)
    description: str | None = None


class ProjectReadSchema(ProjectCreateSchema):
    id: int
    owner_id: int

    model_config = ConfigDict(from_attributes=True)


class TagCreateSchema(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    color: str = Field(default="#4f46e5", pattern=r"^#[0-9a-fA-F]{6}$")


class TagReadSchema(TagCreateSchema):
    id: int

    model_config = ConfigDict(from_attributes=True)


class TaskCreateSchema(BaseModel):
    project_id: int
    title: str = Field(min_length=1, max_length=150)
    description: str | None = None
    deadline: date | None = None
    priority: Priority = Priority.medium
    status: TaskStatus = TaskStatus.planned


class TaskUpdateSchema(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=150)
    description: str | None = None
    deadline: date | None = None
    priority: Priority | None = None
    status: TaskStatus | None = None


class TaskReadSchema(BaseModel):
    id: int
    project_id: int
    title: str
    description: str | None
    deadline: date | None
    priority: Priority
    status: TaskStatus

    model_config = ConfigDict(from_attributes=True)


class TaskTagCreateSchema(BaseModel):
    tag_id: int
    note: str | None = Field(default=None, max_length=255)


class TaskTagReadSchema(BaseModel):
    task_id: int
    tag_id: int
    note: str | None
    tag: TagReadSchema

    model_config = ConfigDict(from_attributes=True)


class TimeEntryCreateSchema(BaseModel):
    task_id: int
    minutes_spent: int = Field(gt=0, le=1440)
    work_date: date
    comment: str | None = None


class TimeEntryUpdateSchema(BaseModel):
    minutes_spent: int | None = Field(default=None, gt=0, le=1440)
    work_date: date | None = None
    comment: str | None = None


class TimeEntryReadSchema(BaseModel):
    id: int
    task_id: int
    minutes_spent: int
    work_date: date
    comment: str | None

    model_config = ConfigDict(from_attributes=True)


class TaskDetailsSchema(TaskReadSchema):
    time_entries: list[TimeEntryReadSchema]
    task_tags: list[TaskTagReadSchema]


class ProjectDetailsSchema(ProjectReadSchema):
    tasks: list[TaskDetailsSchema]
