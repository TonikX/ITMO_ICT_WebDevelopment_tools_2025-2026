from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from time_manager.infra.persistence.models import ProjectOrm, TagOrm, TaskOrm, TaskTagOrm, TimeEntryOrm, UserOrm


class SqlAlchemyUserRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_id(self, user_id: int) -> UserOrm | None:
        return self.session.get(UserOrm, user_id)

    def get_by_email(self, email: str) -> UserOrm | None:
        return self.session.scalar(select(UserOrm).where(UserOrm.email == email))

    def list(self) -> Sequence[UserOrm]:
        return self.session.scalars(select(UserOrm).order_by(UserOrm.id)).all()

    def add(self, user: UserOrm) -> UserOrm:
        self.session.add(user)
        return user


class SqlAlchemyTimeManagerRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add_project(self, project: ProjectOrm) -> ProjectOrm:
        self.session.add(project)
        return project

    def list_projects(self, owner_id: int) -> Sequence[ProjectOrm]:
        return self.session.scalars(
            select(ProjectOrm).where(ProjectOrm.owner_id == owner_id).order_by(ProjectOrm.id)
        ).all()

    def get_project(self, project_id: int, owner_id: int, *, details: bool = False) -> ProjectOrm | None:
        statement = select(ProjectOrm).where(ProjectOrm.id == project_id, ProjectOrm.owner_id == owner_id)
        if details:
            statement = statement.options(
                selectinload(ProjectOrm.tasks).selectinload(TaskOrm.time_entries),
                selectinload(ProjectOrm.tasks).selectinload(TaskOrm.task_tags).selectinload(TaskTagOrm.tag),
            )
        return self.session.scalar(statement)

    def add_task(self, task: TaskOrm) -> TaskOrm:
        self.session.add(task)
        return task

    def list_tasks(self, owner_id: int) -> Sequence[TaskOrm]:
        return self.session.scalars(
            select(TaskOrm).join(ProjectOrm).where(ProjectOrm.owner_id == owner_id).order_by(TaskOrm.id)
        ).all()

    def get_task(self, task_id: int, owner_id: int, *, details: bool = False) -> TaskOrm | None:
        statement = select(TaskOrm).join(ProjectOrm).where(TaskOrm.id == task_id, ProjectOrm.owner_id == owner_id)
        if details:
            statement = statement.options(
                selectinload(TaskOrm.time_entries),
                selectinload(TaskOrm.task_tags).selectinload(TaskTagOrm.tag),
            )
        return self.session.scalar(statement)

    def add_tag(self, tag: TagOrm) -> TagOrm:
        self.session.add(tag)
        return tag

    def get_tag(self, tag_id: int) -> TagOrm | None:
        return self.session.get(TagOrm, tag_id)

    def get_tag_by_name(self, name: str) -> TagOrm | None:
        return self.session.scalar(select(TagOrm).where(TagOrm.name == name))

    def list_tags(self) -> Sequence[TagOrm]:
        return self.session.scalars(select(TagOrm).order_by(TagOrm.name)).all()

    def add_task_tag(self, link: TaskTagOrm) -> TaskTagOrm:
        self.session.add(link)
        return link

    def get_task_tag(self, task_id: int, tag_id: int) -> TaskTagOrm | None:
        return self.session.get(TaskTagOrm, {"task_id": task_id, "tag_id": tag_id})

    def add_time_entry(self, entry: TimeEntryOrm) -> TimeEntryOrm:
        self.session.add(entry)
        return entry

    def list_time_entries(self, owner_id: int) -> Sequence[TimeEntryOrm]:
        return self.session.scalars(
            select(TimeEntryOrm)
            .join(TaskOrm)
            .join(ProjectOrm)
            .where(ProjectOrm.owner_id == owner_id)
            .order_by(TimeEntryOrm.work_date.desc(), TimeEntryOrm.id.desc())
        ).all()

    def get_time_entry(self, entry_id: int, owner_id: int) -> TimeEntryOrm | None:
        return self.session.scalar(
            select(TimeEntryOrm)
            .join(TaskOrm)
            .join(ProjectOrm)
            .where(TimeEntryOrm.id == entry_id, ProjectOrm.owner_id == owner_id)
        )

    def delete(self, obj: object) -> None:
        self.session.delete(obj)
