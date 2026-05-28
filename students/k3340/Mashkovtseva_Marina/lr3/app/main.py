from fastapi import FastAPI

from app.database import engine
from app.models import Base, ParsedPage
from app.database import SessionLocal

from app.parser_client import send_to_parser
from app.celery_worker import parse_task

app = FastAPI()

Base.metadata.create_all(bind=engine)


@app.get("/")
def home():

    return {"message": "FastAPI works"}


# Обычный вызов парсера
@app.post("/parse")
def parse(url: str):

    result = send_to_parser(url)

    return result


# Асинхронный вызов через Celery
@app.post("/parse_async")
def parse_async(url: str):

    task = parse_task.delay(url)

    return {
        "message": "Task started",
        "task_id": task.id
    }


# Просмотр сохраненных страниц
@app.get("/pages")
def get_pages():

    db = SessionLocal()

    pages = db.query(ParsedPage).all()

    return pages