from collections.abc import Sequence
from typing import cast

from time_manager.application import dto
from time_manager.domain.exceptions import AuthError, ConflictError, NotFoundError
from time_manager.domain.ports import PasswordHasher, TokenProvider, UnitOfWork
from time_manager.infra.persistence.models import ProjectOrm, TagOrm, TaskOrm, TaskTagOrm, TimeEntryOrm, UserOrm


def _apply_updates(instance: object, command: object) -> object:
    for field, value in vars(command).items():
        if value is not None:
            setattr(instance, field, value)
    return instance


class AuthUseCases:
    def __init__(self, uow: UnitOfWork, password_hasher: PasswordHasher, token_provider: TokenProvider) -> None:
        self.uow = uow
        self.password_hasher = password_hasher
        self.token_provider = token_provider

    def register(self, command: dto.RegisterUserCommand) -> UserOrm:
        if self.uow.users.get_by_email(command.email):
            raise ConflictError("Email is already registered")
        user = UserOrm(
            email=command.email,
            full_name=command.full_name,
            hashed_password=self.password_hasher.hash(command.password),
        )
        self.uow.users.add(user)
        self.uow.commit()
        self.uow.refresh(user)
        return user

    def login(self, command: dto.LoginCommand) -> str:
        user = self.uow.users.get_by_email(command.email)
        if user is None or not self.password_hasher.verify(command.password, user.hashed_password):
            raise AuthError("Invalid email or password")
        return self.token_provider.create_access_token(str(user.id))

    def list_users(self) -> Sequence[UserOrm]:
        return self.uow.users.list()

    def change_password(self, user: UserOrm, command: dto.ChangePasswordCommand) -> UserOrm:
        if not self.password_hasher.verify(command.old_password, user.hashed_password):
            raise AuthError("Old password is incorrect")
        user.hashed_password = self.password_hasher.hash(command.new_password)
        self.uow.commit()
        self.uow.refresh(user)
        return user


class TimeManagerUseCases:
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow

    def create_project(self, owner_id: int, command: dto.ProjectCreateCommand) -> ProjectOrm:
        project = ProjectOrm(title=command.title, description=command.description, owner_id=owner_id)
        self.uow.time_manager.add_project(project)
        self.uow.commit()
        self.uow.refresh(project)
        return project

    def list_projects(self, owner_id: int) -> Sequence[ProjectOrm]:
        return self.uow.time_manager.list_projects(owner_id)

    def get_project(self, project_id: int, owner_id: int) -> ProjectOrm:
        project = cast(ProjectOrm | None, self.uow.time_manager.get_project(project_id, owner_id, details=True))
        if project is None:
            raise NotFoundError("Project not found")
        return project

    def update_project(self, project_id: int, owner_id: int, command: dto.ProjectUpdateCommand) -> ProjectOrm:
        project = self.get_project(project_id, owner_id)
        _apply_updates(project, command)
        self.uow.commit()
        self.uow.refresh(project)
        return project

    def delete_project(self, project_id: int, owner_id: int) -> None:
        self.uow.time_manager.delete(self.get_project(project_id, owner_id))
        self.uow.commit()

    def create_task(self, owner_id: int, command: dto.TaskCreateCommand) -> TaskOrm:
        if self.uow.time_manager.get_project(command.project_id, owner_id) is None:
            raise NotFoundError("Project not found")
        task = TaskOrm(**vars(command))
        self.uow.time_manager.add_task(task)
        self.uow.commit()
        self.uow.refresh(task)
        return task

    def list_tasks(self, owner_id: int) -> Sequence[TaskOrm]:
        return self.uow.time_manager.list_tasks(owner_id)

    def get_task(self, task_id: int, owner_id: int) -> TaskOrm:
        task = cast(TaskOrm | None, self.uow.time_manager.get_task(task_id, owner_id, details=True))
        if task is None:
            raise NotFoundError("Task not found")
        return task

    def update_task(self, task_id: int, owner_id: int, command: dto.TaskUpdateCommand) -> TaskOrm:
        task = self.get_task(task_id, owner_id)
        _apply_updates(task, command)
        self.uow.commit()
        self.uow.refresh(task)
        return task

    def delete_task(self, task_id: int, owner_id: int) -> None:
        self.uow.time_manager.delete(self.get_task(task_id, owner_id))
        self.uow.commit()

    def create_tag(self, command: dto.TagCreateCommand) -> TagOrm:
        if self.uow.time_manager.get_tag_by_name(command.name):
            raise ConflictError("Tag already exists")
        tag = TagOrm(name=command.name, color=command.color)
        self.uow.time_manager.add_tag(tag)
        self.uow.commit()
        self.uow.refresh(tag)
        return tag

    def list_tags(self) -> Sequence[TagOrm]:
        return self.uow.time_manager.list_tags()

    def attach_tag(self, task_id: int, owner_id: int, command: dto.TaskTagCommand) -> TaskTagOrm:
        if self.uow.time_manager.get_task(task_id, owner_id) is None:
            raise NotFoundError("Task not found")
        if self.uow.time_manager.get_tag(command.tag_id) is None:
            raise NotFoundError("Tag not found")

        link = self.uow.time_manager.get_task_tag(task_id, command.tag_id)
        if link is None:
            link = TaskTagOrm(task_id=task_id, tag_id=command.tag_id, note=command.note)
            self.uow.time_manager.add_task_tag(link)
        else:
            link.note = command.note
        self.uow.commit()
        self.uow.refresh(link)
        return link

    def create_time_entry(self, owner_id: int, command: dto.TimeEntryCreateCommand) -> TimeEntryOrm:
        if self.uow.time_manager.get_task(command.task_id, owner_id) is None:
            raise NotFoundError("Task not found")
        entry = TimeEntryOrm(**vars(command))
        self.uow.time_manager.add_time_entry(entry)
        self.uow.commit()
        self.uow.refresh(entry)
        return entry

    def list_time_entries(self, owner_id: int) -> Sequence[TimeEntryOrm]:
        return self.uow.time_manager.list_time_entries(owner_id)

    def update_time_entry(self, entry_id: int, owner_id: int, command: dto.TimeEntryUpdateCommand) -> TimeEntryOrm:
        entry = cast(TimeEntryOrm | None, self.uow.time_manager.get_time_entry(entry_id, owner_id))
        if entry is None:
            raise NotFoundError("Time entry not found")
        _apply_updates(entry, command)
        self.uow.commit()
        self.uow.refresh(entry)
        return entry

    def delete_time_entry(self, entry_id: int, owner_id: int) -> None:
        entry = self.uow.time_manager.get_time_entry(entry_id, owner_id)
        if entry is None:
            raise NotFoundError("Time entry not found")
        self.uow.time_manager.delete(entry)
        self.uow.commit()
