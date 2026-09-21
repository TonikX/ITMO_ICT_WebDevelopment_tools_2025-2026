import os
from datetime import datetime
from pathlib import Path

import psycopg
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:123@localhost:5433/time_manager_db",
)
DEFAULT_OWNER_ID = int(os.getenv("PARSER_USER_ID", "2"))


def save_page_title(url: str, title: str, approach: str, owner_id: int) -> int:
    """Сохранить заголовок страницы как задачу Time Manager."""
    now = datetime.utcnow()
    with psycopg.connect(DATABASE_URL) as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                'SELECT 1 FROM "user" WHERE id = %s AND is_active = true',
                (owner_id,),
            )
            if cursor.fetchone() is None:
                raise ValueError(f"Активный пользователь с id={owner_id} не найден")

            cursor.execute(
                """
                INSERT INTO task (
                    title, description, priority, status,
                    created_at, updated_at, owner_id, category_id
                )
                VALUES (%s, %s, 'medium', 'pending', %s, %s, %s, NULL)
                RETURNING id
                """,
                (
                    title[:200],
                    f"[{approach}] Заголовок получен со страницы {url}"[:2000],
                    now,
                    now,
                    owner_id,
                ),
            )
            task_id = cursor.fetchone()[0]
    return int(task_id)
