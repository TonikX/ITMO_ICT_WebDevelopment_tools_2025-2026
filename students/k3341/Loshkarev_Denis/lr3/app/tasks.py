import httpx
from typing import Annotated
from taskiq import TaskiqDepends
from app.tkq import broker
from app.db import get_async_session
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.parser import ParsedPage

@broker.task
async def run_parsing_task(
    url: str, 
    session: Annotated[AsyncSession, TaskiqDepends(get_async_session)]
):
    if not url.startswith(("http://", "https://")):
        url = f"http://{url}"

    parser_service_url = f"http://parser:8000/parse?url={url}"
    async with httpx.AsyncClient() as client:
        response = await client.get(parser_service_url, timeout=10.0)
        data = response.json()

    new_page = ParsedPage(
        url=data['url'],
        title=data['title'],
        content=data['content']
    )
    session.add(new_page)
    await session.commit()
    return {"status": "success", "url": url}

@broker.task(schedule=[{"cron": "* * * * *"}])
async def periodic_parse_qutoq(
    session: Annotated[AsyncSession, TaskiqDepends(get_async_session)]
):
    print("RUNNING PERIODIC TASK: qutoq.site")
    await run_parsing_task(url="http://qutoq.site", session=session)