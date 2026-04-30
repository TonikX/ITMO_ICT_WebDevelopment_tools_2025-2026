from dotenv import load_dotenv
import os
import logging

load_dotenv()
DB_CONFIG = {
    'database': os.getenv('DB_NAME'),
    'user': os.getenv('DB_ADMIN_NICKNAME'),
    'password': os.getenv('DB_PASSWORD'),
    'host': os.getenv('DB_HOST'),
    'port': os.getenv('DB_PORT')
}

USER_AGENT = os.getenv('USER_AGENT')

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)-8s | %(name)s:%(lineno)d | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[
        logging.FileHandler('parser.log', encoding='utf-8', mode='a')
    ]
)

logger = logging.getLogger(__name__)
