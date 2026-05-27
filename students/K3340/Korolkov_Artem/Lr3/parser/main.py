from fastapi import FastAPI, HTTPException
import requests as http_requests

from core import parse_url_and_save

app = FastAPI(title="Page Parser Service")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/parse")
def parse(url: str):
    try:
        return parse_url_and_save(url)
    except http_requests.RequestException as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
