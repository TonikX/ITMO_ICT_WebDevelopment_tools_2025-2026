from fastapi import FastAPI, HTTPException

from app.models import Profession, ProfessionCreate, Warrior, WarriorCreate

app = FastAPI()

temp_professions: list[dict] = [
    {"id": 1, "title": "Воин", "description": "Ближний бой"},
    {"id": 2, "title": "Маг", "description": "Дальний бой и заклинания"},
    {"id": 3, "title": "Лекарь", "description": "Поддержка союзников"},
]

temp_bd: list[dict] = [
    {
        "id": 1,
        "race": "director",
        "name": "Гром",
        "level": 12,
        "profession": {"id": 1, "title": "Воин", "description": "Ближний бой"},
        "skills": [
            {"id": 1, "name": "Удар", "description": "Базовая атака"},
            {"id": 2, "name": "Блок", "description": "Снижение урона"},
        ],
    },
    {
        "id": 2,
        "race": "worker",
        "name": "Архимаг",
        "level": 9,
        "profession": {"id": 2, "title": "Маг", "description": "Дальний бой и заклинания"},
        "skills": [
            {"id": 3, "name": "Огненный шар", "description": "Урон по области"},
        ],
    },
    {
        "id": 3,
        "race": "junior",
        "name": "Светоч",
        "level": 5,
        "profession": {"id": 3, "title": "Лекарь", "description": "Поддержка союзников"},
        "skills": [
            {"id": 4, "name": "Исцеление", "description": "Восстановление здоровья"},
            {"id": 5, "name": "Благословение", "description": "Усиление союзника"},
        ],
    },
]


@app.get("/")
def hello() -> str:
    return "Hello, Artemii!"


@app.get("/warriors_list", response_model=list[Warrior])
def warriors_list() -> list[Warrior]:
    return [Warrior.model_validate(w) for w in temp_bd]


@app.get("/warrior/{warrior_id}", response_model=list[Warrior])
def warrior_get(warrior_id: int) -> list[Warrior]:
    return [Warrior.model_validate(w) for w in temp_bd if w.get("id") == warrior_id]


@app.post("/warrior")
def warrior_add(warrior: WarriorCreate) -> dict:
    body = dict(warrior)
    skills_raw = body.get("skills") or []
    profession_raw = body["profession"]
    entry = {
        "id": body["id"],
        "race": body["race"],
        "name": body["name"],
        "level": body["level"],
        "profession": profession_raw,
        "skills": list(skills_raw),
    }
    Warrior.model_validate(entry)
    temp_bd.append(entry)
    return {"status": 200, "data": entry}


@app.delete("/warrior/delete/{warrior_id}")
def warrior_delete(warrior_id: int) -> dict:
    for i, warrior in enumerate(temp_bd):
        if warrior.get("id") == warrior_id:
            temp_bd.pop(i)
            return {"status": 201, "message": "deleted"}
    raise HTTPException(status_code=404, detail="Not found")


@app.put("/warrior/{warrior_id}", response_model=list[Warrior])
def warrior_update(warrior_id: int, warrior: Warrior) -> list[Warrior]:
    data = warrior.model_dump()
    for i, war in enumerate(temp_bd):
        if war.get("id") == warrior_id:
            temp_bd[i] = data
            return [Warrior.model_validate(w) for w in temp_bd]
    raise HTTPException(status_code=404, detail="Not found")


@app.get("/professions_list", response_model=list[Profession])
def professions_list() -> list[Profession]:
    return [Profession.model_validate(p) for p in temp_professions]


@app.get("/profession/{profession_id}", response_model=list[Profession])
def profession_get(profession_id: int) -> list[Profession]:
    return [Profession.model_validate(p) for p in temp_professions if p.get("id") == profession_id]


@app.post("/profession")
def profession_add(body: ProfessionCreate) -> dict:
    entry = dict(body)
    Profession.model_validate(entry)
    temp_professions.append(entry)
    return {"status": 200, "data": entry}


@app.delete("/profession/delete/{profession_id}")
def profession_delete(profession_id: int) -> dict:
    for i, profession in enumerate(temp_professions):
        if profession.get("id") == profession_id:
            temp_professions.pop(i)
            return {"status": 201, "message": "deleted"}
    raise HTTPException(status_code=404, detail="Not found")


@app.put("/profession/{profession_id}", response_model=list[Profession])
def profession_update(profession_id: int, profession: Profession) -> list[Profession]:
    data = profession.model_dump()
    for i, prof in enumerate(temp_professions):
        if prof.get("id") == profession_id:
            temp_professions[i] = data
            return [Profession.model_validate(p) for p in temp_professions]
    raise HTTPException(status_code=404, detail="Not found")
