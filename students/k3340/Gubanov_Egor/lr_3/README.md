# Лабораторная работа 3

**Студент:** Губанов Егор  
**Группа:** k3340

## Тема

Упаковка FastAPI в Docker, микросервис парсера, вызов парсера через API и очередь Celery + Redis.

## Документация (MkDocs)

https://egorr-gubanov.github.io/ITMO_ICT_WebDevelopment_tools_2025-2026/

## Код

Ветка с полной реализацией: https://github.com/egorr-gubanov/ITMO_ICT_WebDevelopment_tools_2025-2026/tree/lab-3

Корень репозитория в этом PR — тот же проект (Docker Compose, `app/`, `parser_service/`, `celery_app/`).

## Запуск

```bash
cp .env.example .env
docker-compose up --build
```

API: http://127.0.0.1:8000/docs  
Parser: http://127.0.0.1:8001/docs
