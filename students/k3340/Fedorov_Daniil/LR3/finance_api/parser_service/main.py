import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from task2.parser import parse_url_sync


app = FastAPI(title="Parser Service")


class ParseRequest(BaseModel):
    url: str


class ParseResponse(BaseModel):
    url: str
    title: str
    approach: str
    message: str


@app.get("/")
def root():
    return {"message": "Parser service is working"}


@app.post("/parse", response_model=ParseResponse)
def parse(request: ParseRequest):
    try:
        result = parse_url_sync(
            url=request.url,
            approach="http_parser_service"
        )

        return result

    except requests.RequestException as error:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка при загрузке страницы: {error}"
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка при выполнении парсинга: {error}"
        )