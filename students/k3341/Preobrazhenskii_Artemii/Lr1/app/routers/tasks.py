from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.deps import get_current_user
from app.models.models import Task, TaskTag, TimeEntry, User
from app.schemas import TaskCreate, TaskPublic, TaskUpdate, TimeAdd

router = APIRouter()


@router.post("", response_model=TaskPublic)
def create_task(body: TaskCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    task = Task(
        user_id=user.id,
        title=body.title,
        description=body.description,
        deadline=body.deadline,
        priority=body.priority,
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    for tag_id in body.tag_ids:
        db.add(TaskTag(task_id=task.id, tag_id=tag_id))

    db.commit()
    db.refresh(task)

    return task


@router.get("", response_model=list[TaskPublic])
def list_tasks(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    tasks = db.scalars(
        select(Task).where(Task.user_id == user.id)
    ).all()
    return tasks


@router.get("/{task_id}", response_model=TaskPublic)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    task = db.get(Task, task_id)

    if not task or task.user_id != user.id:
        raise HTTPException(status_code=404, detail="Not found")

    return task


@router.put("/{task_id}", response_model=TaskPublic)
def update_task(
    task_id: int,
    body: TaskUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    task = db.get(Task, task_id)

    if not task or task.user_id != user.id:
        raise HTTPException(status_code=404, detail="Not found")

    data = body.model_dump(exclude_unset=True)

    for key, value in data.items():
        setattr(task, key, value)

    db.commit()
    db.refresh(task)

    return task


@router.delete("/{task_id}")
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    task = db.get(Task, task_id)

    if not task or task.user_id != user.id:
        raise HTTPException(status_code=404, detail="Not found")

    db.delete(task)
    db.commit()

    return {"ok": True}


@router.post("/{task_id}/time", response_model=TaskPublic)
def add_time(
    task_id: int,
    body: TimeAdd,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    task = db.get(Task, task_id)

    if not task or task.user_id != user.id:
        raise HTTPException(status_code=404, detail="Not found")

    db.add(TimeEntry(task_id=task.id, minutes=body.minutes))
    db.commit()

    db.refresh(task)
    return task
