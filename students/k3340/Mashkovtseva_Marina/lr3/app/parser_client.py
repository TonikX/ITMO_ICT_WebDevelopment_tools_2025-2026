import requests

from app.database import SessionLocal
from app.models import ParsedPage


def send_to_parser(url: str):

    response = requests.post(
        "http://parser:8001/parse",
        params={"url": url}
    )

    data = response.json()

    db = SessionLocal()

    page = ParsedPage(
        url=data["url"],
        title=data["title"]
    )

    db.add(page)

    db.commit()

    db.close()

    return data