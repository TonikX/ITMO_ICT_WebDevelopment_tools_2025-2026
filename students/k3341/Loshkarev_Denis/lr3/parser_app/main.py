from fastapi import FastAPI, HTTPException
import aiohttp
from bs4 import BeautifulSoup

app = FastAPI()

@app.get("/parse")
async def parse_url(url: str):
    if not url.startswith(("http://", "https://")):
        url = f"http://{url}"
        
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=10) as resp:
                if resp.status != 200:
                    raise HTTPException(status_code=resp.status, detail="Could not fetch site")
                
                html = await resp.text()
                soup = BeautifulSoup(html, 'html.parser')
                
                return {
                    "url": url,
                    "title": soup.title.string if soup.title else "No title",
                    "content": html[:300] # берем кусочек для примера
                }
    except Exception as e:
        # Важно вернуть ошибку, а не просто упасть
        raise HTTPException(status_code=400, detail=f"Invalid request: {str(e)}")