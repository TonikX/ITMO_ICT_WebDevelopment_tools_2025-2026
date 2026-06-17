# Документация по лабораторным работам — Колесников Игорь, К3339

Единая документация (MkDocs + Material) по лабораторным работам:

- **ЛР1** — сервис управления личными финансами на FastAPI;
- **ЛР2** — потоки, процессы и асинхронность;
- **ЛР3** — Docker, источники данных и очереди.

Исходный код лабораторных — в каталогах `Lr1/`, `Lr2/`, `Lr3/`. Документация
собирается из `docs/` по конфигурации `mkdocs.yml`.

## Установка зависимостей

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install mkdocs-material
```

## Запуск документации

Локальный сервер с автоперезагрузкой (по умолчанию http://127.0.0.1:8000):

```bash
mkdocs serve
```

Сборка статического сайта в каталог `site/`:

```bash
mkdocs build
```

## Структура

```
Kolesnikov_Igor/
├── mkdocs.yml
├── docs/
│   ├── index.md
│   ├── lr1/  (index, architecture, database, api, authentication, conclusions)
│   ├── lr2/  (index, task1, task2, comparison, conclusions)
│   └── lr3/  (index, docker, parser, celery, queue, conclusions)
├── Lr1/  Lr2/  Lr3/   # исходный код лабораторных работ
└── README.md
```
