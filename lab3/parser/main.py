import os
import re
import urllib.request

import psycopg2
from fastapi import FastAPI, HTTPException

DB_DSN = os.getenv("DB_DSN", "postgresql://postgres:123@db:5432/travelmates_db")
TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.IGNORECASE | re.DOTALL)

app = FastAPI(title="Parser", version="1.0.0")


def fetch_title(url):
    request = urllib.request.Request(url, headers={"User-Agent": "lab3/1.0"})
    with urllib.request.urlopen(request, timeout=15) as response:
        html = response.read().decode("utf-8", errors="replace")
    match = TITLE_RE.search(html)
    return match.group(1).strip() if match else "(no title)"


def save_title(title):
    con = psycopg2.connect(DB_DSN)
    try:
        with con, con.cursor() as cur:
            cur.execute(
                "INSERT INTO tag (name) VALUES (%s) ON CONFLICT (name) DO NOTHING",
                (title,),
            )
    finally:
        con.close()


@app.post("/parse")
def parse(url: str):
    try:
        title = fetch_title(url)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    save_title(title)
    return {"url": url, "title": title}
