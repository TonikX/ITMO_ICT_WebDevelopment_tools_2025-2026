from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from requests import RequestException

from parser_service.parser import fetch

app = FastAPI(title="Parser service")


class ParseRequest(BaseModel):
    url: str


@app.post("/parse")
def parse(body: ParseRequest):
    try:
        title, description, deadline, priority = fetch(body.url)
        return {
            "title": title,
            "description": description,
            "deadline": deadline,
            "priority": priority,
        }
    except RequestException as e:
        raise HTTPException(status_code=500, detail=str(e))
