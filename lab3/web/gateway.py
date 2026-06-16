import os

import requests
from fastapi import HTTPException

from app.main import app

PARSER_URL = os.getenv("PARSER_URL", "http://parser:8001")


@app.post("/parse", tags=["parser"])
def parse(url: str):
    try:
        response = requests.post(f"{PARSER_URL}/parse", params={"url": url}, timeout=30)
        response.raise_for_status()
    except requests.RequestException as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    return response.json()
