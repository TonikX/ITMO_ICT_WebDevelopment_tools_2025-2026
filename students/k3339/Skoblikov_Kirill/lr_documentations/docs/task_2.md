# Задание: Напишите программу на Python для параллельного парсинга

## Подробности: Напишите программу на Python для параллельного парсинга нескольких веб-страниц с сохранением данных в базу данных с использованием подходов threading, multiprocessing и async. Каждая программа должна парсить информацию с нескольких веб-сайтов, сохранять их в базу данных.

### Реализация:

#### `async_parser.py:`

```python
import asyncio
import asyncpg
import aiohttp
from time import time
from bs4 import BeautifulSoup
from config import DB_CONFIG, USER_AGENT, logger


semaphore = asyncio.Semaphore(10)


async def download_page(session, url):
    headers = {'User-Agent': USER_AGENT}
    async with session.get(url, headers=headers) as response:
        return await response.text()


async def insert_user(pool, login, email, full_name):
    async with semaphore:
        try:
            async with pool.acquire() as conn:
                await conn.execute(
                    'INSERT INTO "user" (login, email, hash_password, full_name) VALUES ($1, $2, $3, $4)',
                    login, email, 'password', full_name
                )
            logger.info('Пользователь %s добавлен в базу', login)
        except asyncpg.UniqueViolationError:
            logger.warning('Пользователь %s уже существует', login)
        except Exception as e:
            logger.error('Ошибка при добавления пользователя %s: %s', login, e, exc_info=True)


async def parse_single_page(url: str, session: aiohttp.ClientSession, pool: asyncpg.Pool):
    try:
        html = await download_page(session, url)
        soup = BeautifulSoup(html, 'html.parser')
        user_links = soup.find_all('a', class_='tm-user-info__username')

        tasks = []
        for user in user_links:
            username = user.text.strip()
            email = f"{username}@mail.habr"
            fullname = f"Андрей Аршавин"
            tasks.append(insert_user(pool, username, email, fullname))

        await asyncio.gather(*tasks)
        logger.info('Скрипт спарсил %d пользователей из %s', len(user_links), url)
    except Exception as e:
        logger.error('Ошибка при парсинге %s: %s', url, e, exc_info=True)


async def parse_and_save(urls: list[str]):
    async with aiohttp.ClientSession() as session:
        pool = await asyncpg.create_pool(min_size=5, max_size=10, **DB_CONFIG)
        tasks = [parse_single_page(url, session, pool) for url in urls]

        await asyncio.gather(*tasks)

        await pool.close()


if __name__ == "__main__":
    url_list = [
        'https://habr.com/ru/all/page1/',
        'https://habr.com/ru/all/page2/',
        'https://habr.com/ru/all/page3/',
        'https://habr.com/ru/all/page4/',
        'https://habr.com/ru/all/page5/',
    ]

    start = time()
    asyncio.run(parse_and_save(url_list))
    end = time()
    print(f"Итоговое время: {end - start} секунд")
```

#### `multiprocessing_parser.py:`

```python
import requests
import psycopg2
from time import time
from multiprocessing import Pool
from bs4 import BeautifulSoup
from config import DB_CONFIG, USER_AGENT, logger


def insert_user(login, email, full_name):
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        cur.execute('INSERT INTO "user" (login, email, hash_password, full_name) VALUES (%s, %s, %s, %s)',
                    (login, email, 'password', full_name))
        conn.commit()
        cur.close()
        conn.close()
        logger.info('Пользователь %s добавлен в базу', login)
    except Exception as e:
        logger.error('Ошибка при добавления пользователя %s: %s', login, e, exc_info=True)


def parse_and_save(url):
    headers = {'User-Agent': USER_AGENT}
    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.text, 'html.parser')
    user_links = soup.find_all('a', class_='tm-user-info__username')
    for user in user_links:
        login = user.text.strip()
        email = f'{login}@mail.habr'
        full_name = "Артем Дзюба"
        insert_user(login, email, full_name)
        logger.info('Пользователь %s добавлен в базу', login)


if __name__ == "__main__":
    urls = [
        'https://habr.com/ru/all/page6/',
        'https://habr.com/ru/all/page7/',
        'https://habr.com/ru/all/page8/',
        'https://habr.com/ru/all/page9/',
        'https://habr.com/ru/all/page10/',
    ]

    start = time()
    with Pool(processes=len(urls)) as pool:
        pool.map(parse_and_save, urls)

    end = time()
    print(f"Итоговое время: {end - start} секунд")
```

#### `threadings_parser.py:`

```python
import threading
from time import time
from multyprocessing_parser import parse_and_save


if __name__ == "__main__":
    urls = [
        'https://habr.com/ru/all/page11/',
        'https://habr.com/ru/all/page12/',
        'https://habr.com/ru/all/page13/',
        'https://habr.com/ru/all/page14/',
        'https://habr.com/ru/all/page15/',
    ]

    start = time()
    threads = []
    for url in urls:
        thread = threading.Thread(target=parse_and_save, args=(url,))
        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()

    end = time()
    print(f"Threading time: {end - start} seconds")
```


## Сравнение результатов:

|       | Asyncio   | Multyprocessing | Threading |
|-------|-----------|-----------------|-----------|
| Время | 1.22 сек. | 3.10 сек.       | 2.89 сек. |


## Итог:
Asyncio выдал наилучший результат, так как, хоть он и работает в одном потоке, но не тратит время на ожидание, пока
ожидается ответ от сервера, event loop отправляет другой запрос на сервер. У threading и multyprocessing результаты похожи
между собой, но сильно хуже asyncio, связано это с накладными расходами при выполнении: создание процессов у multyprocessing
и переключение между потоками у threading
