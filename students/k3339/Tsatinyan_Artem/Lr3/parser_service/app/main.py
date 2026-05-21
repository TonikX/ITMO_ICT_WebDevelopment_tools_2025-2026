from __future__ import annotations

from typing import Any

import httpx
import psycopg2
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, HttpUrl

from app.parser import parse_and_save

app = FastAPI(title="BookCrossing parser service")


class ParseRequest(BaseModel):
    url: HttpUrl


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/parse")
def parse(request: ParseRequest) -> dict[str, Any]:
    try:
        return parse_and_save(str(request.url))
    except httpx.HTTPStatusError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Target URL returned {exc.response.status_code}: {exc.response.text[:200]}",
        ) from exc
    except httpx.RequestError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Target URL is unavailable: {exc}",
        ) from exc
    except psycopg2.Error as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database error: {exc}",
        ) from exc
