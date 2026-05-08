# Лабораторная работа 3

Лабораторная упаковывает приложение, базу данных, парсер и очередь в Docker.

## Сервисы

| Сервис | Назначение | Порт |
| --- | --- | --- |
| `api` | основной FastAPI API | `8003` |
| `parser` | отдельный HTTP parser service | `8004` |
| `postgres` | база данных | `5434` |
| `redis` | брокер Celery | `6380` |
| `worker` | Celery worker | без внешнего порта |

## Эндпоинты

| Метод | Путь | Описание |
| --- | --- | --- |
| `GET` | `/health` | состояние основного API |
| `POST` | `/parse/direct` | основной API вызывает parser-сервис по HTTP |
| `POST` | `/parse/queued` | основной API ставит задачу в Redis/Celery |
| `GET` | `/tasks/{task_id}` | статус фоновой задачи |
| `GET` | `/pages` | последние сохраненные результаты парсинга |
| `POST` | parser `/parse` | прямой вызов parser-сервиса |

## Хранение

Результаты сохраняются в `parsed_pages`.

| Поле | Описание |
| --- | --- |
| `id` | идентификатор |
| `url` | адрес страницы |
| `title` | HTML title |
| `source` | способ вызова: `parser-http` или `celery` |
| `status` | `ok` или `error` |
| `error` | текст ошибки |
| `created_at` | время сохранения |

## Запуск

```bash
docker compose up --build -d
curl -X POST http://localhost:8003/parse/direct -H 'Content-Type: application/json' -d '{"url":"https://example.com"}'
curl -X POST http://localhost:8003/parse/queued -H 'Content-Type: application/json' -d '{"url":"https://example.org"}'
curl http://localhost:8003/pages
```

