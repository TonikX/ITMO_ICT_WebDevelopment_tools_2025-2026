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
