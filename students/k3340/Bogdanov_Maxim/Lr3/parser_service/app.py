from __future__ import annotations

import logging
import sys
from pathlib import Path

from fastapi import FastAPI, HTTPException, status

CURRENT_DIR = Path(__file__).resolve().parent
STUDENT_DIR = CURRENT_DIR.parent.parent
LR1_DIR = STUDENT_DIR / "Lr1"
LR2_DIR = STUDENT_DIR / "Lr2"
if str(LR1_DIR) not in sys.path:
    sys.path.insert(0, str(LR1_DIR))
if str(LR2_DIR) not in sys.path:
    sys.path.insert(0, str(LR2_DIR))

from app.schemas.parser import ParseRequest, ParseResponse  # noqa: E402
from task2.common import ParseError, parse_and_save  # noqa: E402

APPROACH = "http-service"
logger = logging.getLogger(__name__)

app = FastAPI(title="Finance Parser Service", version="1.0.0")


@app.get("/health", tags=["health"])
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/parse", response_model=ParseResponse, tags=["parser"])
def parse_page(payload: ParseRequest) -> ParseResponse:
    try:
        result = parse_and_save(str(payload.url), APPROACH)
    except ParseError as error:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(error)) from error
    except Exception as error:
        logger.exception("Unexpected parser-service error")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Parser service failed to parse the page",
        ) from error

    return ParseResponse(
        url=result.url,
        title=result.title,
        approach=result.approach,
        page_id=result.page_id,
    )
