import uvicorn
from fastapi import FastAPI, HTTPException
from parser import parse_and_save
from config import logger

app = FastAPI()


@app.post("/parse")
async def parse(request: list[str] | str):
    try:
        if type(request) == str:
            temp = request
            request = [temp]

        await parse_and_save(request)

        return {"status": "Parsing completed"}
    except Exception as e:
        logger.error('Возникла ошибка: %s', e, exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0")
