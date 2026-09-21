# Лабораторная работа 2

Потоки, процессы и асинхронность в Python.

## Быстрый запуск

```bash
cd students/k3340/Bogdanov_Maxim/Lr2
python3 -m pip install -r requirements.txt
python3 -m pytest -q
```

Полный отчёт находится в `students/k3340/Bogdanov_Maxim/lab_reports/docs/lr2/index.md`.

Задача 1:

```bash
python3 task1/threading_sum.py --workers 4
python3 task1/multiprocessing_sum.py --workers 4
python3 task1/async_sum.py --workers 4
python3 task1/multiprocessing_sum.py --workers 4 --limit 10000000 --method iterative
```

Задача 2:

```bash
python3 task2/threading_parser.py --workers 3
python3 task2/multiprocessing_parser.py --workers 3
python3 task2/async_parser.py --workers 3
python3 task2/async_parser.py --workers 3 --url-source external
```

По умолчанию парсеры используют локальные HTML-страницы из `task2/sample_pages`, чтобы проверка не зависела от доступности внешних сайтов. Локальные страницы и внешний набор URL подобраны под тему личных финансов: вклады, курсы валют, регулярные расходы и финансово-экономические источники.

Для записи в PostgreSQL из первой лабораторной можно передать тот же URL базы:

```bash
export LR2_DATABASE_URL="postgresql+psycopg://postgres:postgres@localhost:5432/finance_tracker"
python3 task2/async_parser.py --workers 3 --url-source external
```
