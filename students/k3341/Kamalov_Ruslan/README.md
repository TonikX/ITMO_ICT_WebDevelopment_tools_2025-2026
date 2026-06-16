# Камалов Руслан, К3341

Материалы по лабораторным работам дисциплины "Средства Web-программирования".

## Структура

| Путь | Содержимое |
| --- | --- |
| `Lr1/report.md` | отчет по FastAPI-приложению |
| `Lr2/report.md` | отчет по потокам, процессам и асинхронности |
| `Lr3/report.md` | отчет по Docker, HTTP-парсеру и очереди |
| `app/` | основное FastAPI-приложение |
| `parser_service/` | отдельный HTTP-сервис парсера |
| `concurrency/` | программы для ЛР2 |
| `migrations/` | Alembic-миграции |
| `docker-compose.yml` | запуск API, PostgreSQL, Redis, Celery и парсера |

## Запуск

```bash
cd students/k3341/Kamalov_Ruslan
cp .env.example .env
docker compose up --build
```

Документация API будет доступна по адресу `http://localhost:8000/docs`.
