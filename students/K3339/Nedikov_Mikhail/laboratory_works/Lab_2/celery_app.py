import os

from celery import Celery

from task_2.parser_main import _parse_and_save_async, parse_and_save

from sqlalchemy.ext.asyncio import create_async_engine
import asyncio

DB_URL = os.getenv("DB_URL")


# Создаем Celery приложение
celery_app = Celery(
    'parser_tasks',
    broker='redis://redis:6379/0',
    backend='redis://redis:6379/0'
)

# Настройки Celery
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,
    task_soft_time_limit=25 * 60,
)


@celery_app.task(bind=True, name='parse_url_task')
def parse_url_task(self, url: str, user_id: int = 3):
    """
    Задача для парсинга URL через Celery
    """
    try:
        self.update_state(state='PROGRESS', meta={'url': url, 'status': 'parsing_started'})

        async def run():
            engine = create_async_engine(DB_URL)
            try:
                await _parse_and_save_async(url, user_id, engine)
            finally:
                await engine.dispose()

        asyncio.run(run())

        return {
            'status': 'SUCCESS',
            'url': url,
            'user_id': user_id,
            'message': f'Successfully parsed {url}'
        }
    except Exception as e:
        self.update_state(state='FAILURE', meta={'url': url, 'error': str(e)})
        raise


@celery_app.task(name='parse_batch_task')
def parse_batch_task(urls: list[str], user_id: int = 3):
    """
    Массовый парсинг - выполняется в Celery worker
    """
    results = []
    errors = []

    for url in urls:
        try:
            parse_and_save(url, user_id)
            results.append({'url': url, 'status': 'success'})
        except Exception as e:
            errors.append({'url': url, 'error': str(e)})

    return {
        'total': len(urls),
        'success': len(results),
        'failed': len(errors),
        'results': results,
        'errors': errors
    }