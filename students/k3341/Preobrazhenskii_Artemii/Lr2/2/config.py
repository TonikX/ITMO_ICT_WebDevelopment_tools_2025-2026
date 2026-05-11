import os

from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.environ["DATABASE_URL"]
USER_ID = int(os.environ["USER_ID"])
URLS = [part.strip() for part in os.environ["URLS"].split(",") if part.strip()]
