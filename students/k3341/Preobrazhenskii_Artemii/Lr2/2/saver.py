import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "Lr1"))

from app.db.database import SessionLocal
from app.models.models import Task, User


def ensure_user():
    with SessionLocal() as db:
        if db.query(User).filter_by(login="parser").first() is None:
            db.add(User(login="parser", email="parser@local", password_hash="x"))
            db.commit()


def save_task(title, description, deadline, priority):
    with SessionLocal() as db:
        user = db.query(User).filter_by(login="parser").one()
        db.add(
            Task(
                user_id=user.id,
                title=title,
                description=description,
                deadline=deadline,
                priority=priority,
            )
        )
        db.commit()
