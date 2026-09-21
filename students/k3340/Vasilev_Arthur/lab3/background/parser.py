import requests
from bs4 import BeautifulSoup

REQUEST_TIMEOUT = 20
USER_AGENT = "TimeManagerCeleryLab/1.0"


def parse_title(url: str) -> str:
    response = requests.get(
        url,
        timeout=REQUEST_TIMEOUT,
        headers={"User-Agent": USER_AGENT},
    )
    response.raise_for_status()

    title = BeautifulSoup(response.text, "html.parser").title
    if title is None:
        return "Страница без заголовка"
    return title.get_text(" ", strip=True) or "Страница без заголовка"
