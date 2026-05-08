from datetime import date, datetime

from sqlalchemy import Date, DateTime, Enum, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from time_manager.domain.enums import Priority, TaskStatus
from time_manager.infra.persistence.database import Base


class UserOrm(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(255))
    hashed_password: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    projects: Mapped[list["ProjectOrm"]] = relationship(back_populates="owner", cascade="all, delete-orphan")


class ProjectOrm(Base):
    __tablename__ = "projects"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(150), index=True)
    description: Mapped[str | None] = mapped_column(Text)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))

    owner: Mapped[UserOrm] = relationship(back_populates="projects")
    tasks: Mapped[list["TaskOrm"]] = relationship(back_populates="project", cascade="all, delete-orphan")


class TaskTagOrm(Base):
    __tablename__ = "task_tags"

    task_id: Mapped[int] = mapped_column(ForeignKey("tasks.id", ondelete="CASCADE"), primary_key=True)
    tag_id: Mapped[int] = mapped_column(ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True)
    note: Mapped[str | None] = mapped_column(String(255))

    task: Mapped["TaskOrm"] = relationship(back_populates="task_tags")
    tag: Mapped["TagOrm"] = relationship(back_populates="task_tags")


class TaskOrm(Base):
    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(150), index=True)
    description: Mapped[str | None] = mapped_column(Text)
    deadline: Mapped[date | None] = mapped_column(Date)
    priority: Mapped[Priority] = mapped_column(Enum(Priority), default=Priority.medium)
    status: Mapped[TaskStatus] = mapped_column(Enum(TaskStatus), default=TaskStatus.planned)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))

    project: Mapped[ProjectOrm] = relationship(back_populates="tasks")
    time_entries: Mapped[list["TimeEntryOrm"]] = relationship(back_populates="task", cascade="all, delete-orphan")
    task_tags: Mapped[list[TaskTagOrm]] = relationship(back_populates="task", cascade="all, delete-orphan")


class TagOrm(Base):
    __tablename__ = "tags"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(80), unique=True, index=True)
    color: Mapped[str] = mapped_column(String(7), default="#4f46e5")

    task_tags: Mapped[list[TaskTagOrm]] = relationship(back_populates="tag", cascade="all, delete-orphan")


class TimeEntryOrm(Base):
    __tablename__ = "time_entries"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    task_id: Mapped[int] = mapped_column(ForeignKey("tasks.id", ondelete="CASCADE"))
    minutes_spent: Mapped[int] = mapped_column(Integer)
    work_date: Mapped[date] = mapped_column(Date)
    comment: Mapped[str | None] = mapped_column(Text)

    task: Mapped[TaskOrm] = relationship(back_populates="time_entries")
