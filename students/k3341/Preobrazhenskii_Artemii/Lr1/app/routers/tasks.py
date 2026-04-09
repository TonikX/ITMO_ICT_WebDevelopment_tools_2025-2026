from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.db.database import get_db
from app.deps import get_current_user
from app.models.models import Tag, Task, TaskTag, TimeEntry, User
from app.schemas import (
    TagPublic,
    TaskCreate,
    TaskDeadlineNear,
    TaskPublic,
    TaskTagNested,
    TaskTimeSummary,
    TaskUpdate,
    TimeAdd,
    TimeEntryPublic,
)

router = APIRouter()

_task_opts = (
    selectinload(Task.time_entries),
    selectinload(Task.tag_links).selectinload(TaskTag.tag),
)


def _serialize(task: Task) -> TaskPublic:
    return TaskPublic(
        id=task.id,
        title=task.title,
        description=task.description,
        deadline=task.deadline,
        priority=task.priority,
        tags=[
            TaskTagNested(tag=TagPublic.model_validate(link.tag), linked_at=link.linked_at)
            for link in sorted(task.tag_links, key=lambda x: x.linked_at)
        ],
        time_entries=[
            TimeEntryPublic.model_validate(e)
            for e in sorted(task.time_entries, key=lambda x: x.recorded_at)
        ],
    )


def _task(db: Session, task_id: int, user_id: int, *, eager: bool) -> Task:
    stmt = select(Task).where(Task.id == task_id, Task.user_id == user_id)
    if eager:
        stmt = stmt.options(*_task_opts)
    task = db.scalars(stmt).first()
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
    return task


def _ensure_tags(db: Session, tag_ids: list[int]) -> None:
    uniq = list(dict.fromkeys(tag_ids))
    if not uniq:
        return
    n = db.scalar(select(func.count()).select_from(Tag).where(Tag.id.in_(uniq)))
    if n != len(uniq):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid tags")


def _set_tags(db: Session, task: Task, tag_ids: list[int]) -> None:
    _ensure_tags(db, tag_ids)
    for link in list(task.tag_links):
        db.delete(link)
    for tid in dict.fromkeys(tag_ids):
        db.add(TaskTag(task_id=task.id, tag_id=tid))


@router.post("", response_model=TaskPublic, status_code=status.HTTP_201_CREATED)
def create_task(body: TaskCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> TaskPublic:
    _ensure_tags(db, body.tag_ids)
    task = Task(
        user_id=user.id,
        title=body.title,
        description=body.description,
        deadline=body.deadline,
        priority=body.priority,
    )
    db.add(task)
    db.flush()
    for tid in dict.fromkeys(body.tag_ids):
        db.add(TaskTag(task_id=task.id, tag_id=tid))
    db.commit()
    return _serialize(_task(db, task.id, user.id, eager=True))


@router.get("", response_model=list[TaskPublic])
def list_tasks(db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> list[TaskPublic]:
    stmt = (
        select(Task)
        .where(Task.user_id == user.id)
        .options(*_task_opts)
        .order_by(Task.id)
    )
    return [_serialize(t) for t in db.scalars(stmt).all()]


@router.get("/report/time-by-task", response_model=list[TaskTimeSummary])
def report_time_by_task(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[TaskTimeSummary]:
    total = func.coalesce(func.sum(TimeEntry.minutes), 0)
    stmt = (
        select(Task.id, Task.title, total)
        .outerjoin(TimeEntry, TimeEntry.task_id == Task.id)
        .where(Task.user_id == user.id)
        .group_by(Task.id, Task.title)
        .order_by(Task.id)
    )
    return [
        TaskTimeSummary(task_id=row[0], title=row[1], total_minutes=int(row[2]))
        for row in db.execute(stmt).all()
    ]


@router.get("/deadlines/upcoming", response_model=list[TaskDeadlineNear])
def deadlines_upcoming(
    days: int = Query(default=7, ge=1, le=366),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[TaskDeadlineNear]:
    now = datetime.now(timezone.utc)
    until = now + timedelta(days=days)
    stmt = (
        select(Task)
        .where(
            Task.user_id == user.id,
            Task.deadline.isnot(None),
            Task.deadline >= now,
            Task.deadline <= until,
        )
        .order_by(Task.deadline)
    )
    rows = db.scalars(stmt).all()
    return [
        TaskDeadlineNear(id=t.id, title=t.title, deadline=t.deadline, priority=t.priority)
        for t in rows
    ]


@router.get("/{task_id}", response_model=TaskPublic)
def get_task(task_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> TaskPublic:
    return _serialize(_task(db, task_id, user.id, eager=True))


@router.put("/{task_id}", response_model=TaskPublic)
def update_task(
    task_id: int,
    body: TaskUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> TaskPublic:
    task = _task(db, task_id, user.id, eager=False)
    patch = body.model_dump(exclude_unset=True)
    tag_ids = patch.pop("tag_ids", None)
    for name, value in patch.items():
        setattr(task, name, value)
    if tag_ids is not None:
        _set_tags(db, task, tag_ids)
    db.commit()
    return _serialize(_task(db, task_id, user.id, eager=True))


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> None:
    db.delete(_task(db, task_id, user.id, eager=False))
    db.commit()


@router.post("/{task_id}/time", response_model=TaskPublic)
def add_time(
    task_id: int,
    body: TimeAdd,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> TaskPublic:
    task = _task(db, task_id, user.id, eager=False)
    db.add(TimeEntry(task_id=task.id, minutes=body.minutes))
    db.commit()
    return _serialize(_task(db, task_id, user.id, eager=True))
