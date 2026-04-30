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


async def parse_single_page(url: str, session: aiohttp.ClientSession, pool: asyncpg.Pool):
    try:
        html = await download_page(session, url)
        soup = BeautifulSoup(html, 'html.parser')
        user_links = soup.find_all('a', class_='tm-user-info__username')

        tasks = []
        for user in user_links:
            login = user.text.strip()
            email = f"{login}@mail.habr"
            fullname = f"Андрей Аршавин"
            tasks.append(insert_user(pool, login, email, fullname))

        await asyncio.gather(*tasks)
        logger.info('Скрипт спарсил %d пользователей из %s', len(user_links), url)
    except Exception as e:
        logger.error('Ошибка при парсинге %s: %s', url, e, exc_info=True)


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
