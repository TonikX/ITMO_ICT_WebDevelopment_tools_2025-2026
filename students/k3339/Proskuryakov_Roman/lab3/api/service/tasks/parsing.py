from typing import Any

from celery.utils.log import get_task_logger

from ..clients import parse_batch_sync
from .celery_app import celery_app
from .storage import save_pages

logger = get_task_logger(__name__)

# Справочные страницы, которые обновляет периодическая задача.
REFERENCE_URLS = [
    "https://en.wikipedia.org/wiki/Personal_finance",
    "https://en.wikipedia.org/wiki/Budget",
    "https://en.wikipedia.org/wiki/Compound_interest",
    "https://www.cbr.ru/",
]


@celery_app.task(name="parser.parse_urls", bind=True, max_retries=2, default_retry_delay=10)
def parse_urls(self, urls: list[str]) -> dict[str, Any]:
    """Разобрать ссылки через сервис-парсер и сохранить результат.

    Недоступный парсер — повод повторить попытку, а не провалить задачу:
    контейнер мог просто перезапускаться.
    """
    logger.info("Разбираем %d ссылок", len(urls))

    try:
        response = parse_batch_sync(urls)
    except Exception as exc:
        logger.warning("Парсер недоступен: %s", exc)
        raise self.retry(exc=exc) from exc

    saved = save_pages(response["parsed"])
    logger.info("Сохранено %d, не удалось %d", len(saved), len(response["failed"]))

    return {"saved": saved, "failed": response["failed"], "parser_elapsed": response["elapsed"]}


@celery_app.task(name="parser.refresh_reference_pages")
def refresh_reference_pages() -> dict[str, str]:
    """Периодическая задача: поставить в очередь обновление справочных страниц.

    Сама она ничего не парсит, а ставит обычную задачу — так расписание не
    блокируется надолго и повторные попытки достаются тому, кто умеет их делать.
    """
    task = parse_urls.delay(REFERENCE_URLS)
    logger.info("Плановое обновление поставлено в очередь: %s", task.id)
    return {"task_id": task.id, "urls": str(len(REFERENCE_URLS))}
