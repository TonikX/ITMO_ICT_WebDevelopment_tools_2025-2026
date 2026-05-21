# Celery и Redis

## Зачем очередь

Парсинг страницы может занять секунды: DNS, TLS, медленный сервер. Если держать клиента на `POST /parse/` — соединение висит.

Celery + Redis — классическая схема: api быстро отвечает «задача принята», worker делает работу в фоне.

## Что где лежит

| Файл | Назначение |
|------|------------|
| `celery_app/celery.py` | создание приложения Celery, `beat_schedule` |
| `celery_app/tasks.py` | задачи `parse_url`, `check_parser_health` |

Один и тот же app для worker и beat:

```bash
celery -A celery_app.celery:celery_app worker --loglevel=info
celery -A celery_app.celery:celery_app beat --loglevel=info
```

## Redis

`REDIS_URL=redis://redis:6379/0` — и брокер, и backend результатов.

В compose сервис `redis` с healthcheck, api и worker стартуют после того, как Redis отвечает на `ping`.

## Задача `parse_url`

Worker не дублирует код BeautifulSoup. Он просто вызывает parser по HTTP:

```text
POST http://parser:8001/parse
{"url": "..."}
```

Так парсинг остаётся в одном месте — в `parser_service`.

При ошибке задача падает с понятным текстом, в статусе api поле `error`.

## Периодическая задача `check_parser_health`

Раз в **300 секунд** (настраивается через `PARSER_HEALTH_CHECK_INTERVAL_SECONDS`) beat отправляет задачу, которая делает `GET {PARSER_URL}/docs`.

Результат:

- `status: ok` — parser отвечает
- `status: unavailable` — что-то не так с сетью или сервисом

Это не «для галочки»: если parser упал ночью, в логах worker будут неудачные проверки, не дожидаясь ручного curl.

Расписание в `celery_app.conf.beat_schedule`.

## Сервисы в compose

| Сервис | Команда |
|--------|---------|
| `celery_worker` | `celery ... worker` |
| `celery_beat` | `celery ... beat` |

Оба собираются из того же `Dockerfile`, что и api.

## Если Redis недоступен

`POST /parse/async` вернёт **503** с текстом ошибки подключения — не «Internal Server Error» без объяснений.

## Локальный запуск без Docker

Нужны три процесса плюс parser и PostgreSQL:

```bash
redis-server
uvicorn parser_service.main:app --port 8001
celery -A celery_app.celery:celery_app worker --loglevel=info
uvicorn app.main:app --port 8000
```

В `.env` тогда `REDIS_URL=redis://127.0.0.1:6379/0`.
