import requests
from bs4 import BeautifulSoup

def parse_title(url):
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        title = soup.title.string if soup.title else "No title found"
        return {"url": url, "title": title, "status": "success"}
    except Exception as e:
        return {"url": url, "error": str(e), "status": "failed"}