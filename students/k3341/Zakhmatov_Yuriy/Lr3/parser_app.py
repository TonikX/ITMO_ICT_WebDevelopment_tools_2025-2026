from fastapi import FastAPI, HTTPException
import requests
from typing import Dict, Any
import time
from connection import init_db, get_session
from sqlmodel import select, func
from bs4 import BeautifulSoup
from datetime import datetime
from models import ParsedPage

app = FastAPI()


@app.on_event("startup")
def on_startup():
    init_db()
    print("Parser database initialized")


def parse_and_save(url: str) -> Dict[str, Any]:
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        title = soup.title.string if soup.title else "No title"
        if title:
            title = title.strip()

        with next(get_session()) as session:
            existing = session.exec(
                select(ParsedPage).where(ParsedPage.url == url)
            ).first()

            if existing:
                existing.title = title
                existing.parsed_at = datetime.now()
            else:
                page = ParsedPage(url=url, title=title)
                session.add(page)

            session.commit()

        return {
            "status": "success",
            "url": url,
            "title": title,
            "message": f"Successfully parsed: {title[:50]}..."
        }
    except requests.exceptions.RequestException as e:
        return {
            "status": "error",
            "url": url,
            "error": str(e),
            "message": f"Failed to parse URL: {str(e)}"
        }
    except Exception as e:
        return {
            "status": "error",
            "url": url,
            "error": str(e),
            "message": f"Unexpected error: {str(e)}"
        }


@app.get("/")
def read_root():
    return {
        "message": "Web Parser API",
        "endpoints": {
            "parse": "POST /parse - Parse a URL",
            "health": "GET /health - Health check",
            "stats": "GET /stats - Get parsing statistics"
        }
    }


@app.post("/parse")
def parse_url(url: str):

    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url

    result = parse_and_save(url)

    if result["status"] == "error":
        raise HTTPException(status_code=500, detail=result["message"])

    return result


@app.get("/health")
def health_check():
    return {"status": "healthy", "timestamp": time.time()}


@app.get("/stats")
def get_stats():
    try:
        with next(get_session()) as session:
            total = session.exec(select(func.count()).select_from(ParsedPage)).one()

            unique = session.exec(select(func.count(ParsedPage.url))).one()

            recent = session.exec(
                select(ParsedPage).order_by(ParsedPage.parsed_at.desc()).limit(10)
            ).all()

        return {
            "total_parsed": total,
            "unique_urls": unique,
            "recent_parses": [
                {"url": row.url, "title": row.title, "parsed_at": row.parsed_at.isoformat()}
                for row in recent
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8001)

