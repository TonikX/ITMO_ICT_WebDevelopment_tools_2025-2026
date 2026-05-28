import asyncio

import httpx
from sqlalchemy.ext.asyncio import create_async_engine
from sqlmodel.ext.asyncio.session import AsyncSession

from app.celery_app import celery_app
from app.core.config import settings
from app.models import Interest


async def _parse_and_save(url: str) -> dict:
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(
            f"{settings.parser_service_url}/parse",
            json={"url": url},
        )
        response.raise_for_status()
    data = response.json()

    engine = create_async_engine(settings.database_url)
    try:
        async with AsyncSession(engine, expire_on_commit=False) as session:
            interest = Interest(
                name=data["title"][:255],
                description=f"Parsed from {data['url']}",
            )
            session.add(interest)
            await session.commit()
            await session.refresh(interest)
            interest_id = interest.id
    finally:
        await engine.dispose()

    return {"url": data["url"], "title": data["title"], "interest_id": interest_id}


@celery_app.task(name="parse_and_save")
def parse_and_save_task(url: str) -> dict:
    return asyncio.run(_parse_and_save(url))
