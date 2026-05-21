from contextlib import asynccontextmanager
from datetime import datetime

import httpx
from bs4 import BeautifulSoup
from fastapi import Depends, FastAPI, HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession

from parser_service.connection import get_session, init_db
from parser_service.models import Page
from parser_service.schemas import ParseRequest, ParseResponse


@asynccontextmanager
async def lifespan(_: FastAPI):
    await init_db()
    yield


app = FastAPI(lifespan=lifespan)


@app.post("/parse", response_model=ParseResponse)
async def parse_page(
    payload: ParseRequest,
    session: AsyncSession = Depends(get_session),
) -> ParseResponse:
    url = str(payload.url)
    try:
        async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
            response = await client.get(url)
            response.raise_for_status()
            html = response.text
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    soup = BeautifulSoup(html, "html.parser")
    title_tag = soup.find("title")
    title = title_tag.text.strip() if title_tag else "No title"

    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    page = Page(url=url, title=title, created_at=created_at)
    session.add(page)
    await session.commit()
    await session.refresh(page)

    if page.id is None:
        raise HTTPException(status_code=500, detail="Failed to save parsed page")

    return ParseResponse(
        message="Parsing completed",
        url=url,
        title=title,
        page_id=page.id,
    )
