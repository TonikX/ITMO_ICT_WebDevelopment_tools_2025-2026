# Лабораторная работа 2 — потоки, процессы, асинхронность

## Структура

- `sums/threading_sum.py`, `multiprocessing_sum.py`, `async_sum.py` — задача суммы;
- `parsers/threading_parser.py`, `multiprocessing_parser.py`, `async_parser.py` — загрузка страниц и запись заголовков в PostgreSQL;
- `common/` — одинаковое разбиение диапазона, извлечение `<title>` и сохранение;
- `DEFENSE.md` — полный конспект для защиты;
- `docs/RESULTS.md` — шаблон и интерпретация замеров.

## Подготовка

Сначала запустите PostgreSQL и примените миграцию Lr1:

```bash
cd ../Lr1
docker compose up -d db
docker compose run --rm api alembic upgrade head
cd ../Lr2
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export DATABASE_URL=postgresql://finance:finance@localhost:5433/finance
cd ..
```

Команды нужно выполнять из корня всего репозитория, чтобы импорт `Lr2...` был доступен:

```bash
python -m Lr2.sums.threading_sum
python -m Lr2.sums.multiprocessing_sum
python -m Lr2.sums.async_sum
python -m Lr2.sums.benchmark

python -m Lr2.parsers.threading_parser
python -m Lr2.parsers.multiprocessing_parser
python -m Lr2.parsers.async_parser
```

Полностью изолированный вариант без локального Python/PostgreSQL:

```bash
cd Lr2
docker compose run --rm runner python -m Lr2.sums.benchmark
docker compose run --rm runner python -m Lr2.parsers.threading_parser
docker compose run --rm runner python -m Lr2.parsers.multiprocessing_parser
docker compose run --rm runner python -m Lr2.parsers.async_parser
```

Все реализации считают одно и то же значение: `N * (N + 1) // 2`. Диапазон всё равно делится на независимые поддиапазоны, как требует задание. Формула необходима, потому что Python-перебор `10^13` чисел занял бы неприемлемое время.
