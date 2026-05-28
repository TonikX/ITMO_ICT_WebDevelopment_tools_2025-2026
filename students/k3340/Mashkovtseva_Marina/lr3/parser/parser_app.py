from fastapi import FastAPI

from parser.parser import parse_site

app = FastAPI()


@app.post("/parse")
def parse(url: str):

    result = parse_site(url)

    return result