from sqlmodel import Session

from app.db.connection import engine
from app.models.task import Task
from app.models.user import User
from background.celery_app import celery_app
from background.parser import parse_title


@celery_app.task(name="parse_url")
def parse_url(url: str, user_id: int) -> dict[str, object]:
    """Получить заголовок страницы и сохранить его как задачу пользователя."""
    title = parse_title(url)

    with Session(engine) as session:
        user = session.get(User, user_id)
        if user is None or not user.is_active:
            raise ValueError("Активный пользователь не найден")

        task = Task(
            title=title[:200],
            description=f"Заголовок получен со страницы {url}"[:2000],
            owner_id=user_id,
        )
        session.add(task)
        session.commit()
        session.refresh(task)

        return {"task_id": task.id, "url": url, "title": title}
