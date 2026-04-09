from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import selectinload
from sqlmodel import Session, select

from app.connection import get_session, init_db
from app.models import (
    Profession,
    ProfessionDefault,
    ProfessionPatch,
    Skill,
    SkillDefault,
    SkillPatch,
    SkillWarriorLink,
    Warrior,
    WarriorCreate,
    WarriorPatch,
    WarriorResponse,
)

app = FastAPI()


@app.on_event("startup")
def on_startup() -> None:
    init_db()


def _warrior_response(session: Session, warrior_id: int) -> WarriorResponse:
    w = session.exec(
        select(Warrior)
        .where(Warrior.id == warrior_id)
        .options(selectinload(Warrior.profession), selectinload(Warrior.skills))
    ).first()
    if w is None:
        raise HTTPException(status_code=404, detail="Warrior not found")
    return WarriorResponse.model_validate(w)


@app.get("/")
def hello() -> str:
    return "Hello, Artemii!"


@app.get("/warriors_list", response_model=list[WarriorResponse])
def warriors_list(session: Session = Depends(get_session)) -> list[WarriorResponse]:
    rows = session.exec(
        select(Warrior).options(selectinload(Warrior.profession), selectinload(Warrior.skills))
    ).all()
    return [WarriorResponse.model_validate(w) for w in rows]


@app.get("/warrior/{warrior_id}", response_model=WarriorResponse)
def warriors_get(warrior_id: int, session: Session = Depends(get_session)) -> WarriorResponse:
    return _warrior_response(session, warrior_id)


@app.post("/warrior")
def warriors_create(
    warrior: WarriorCreate,
    session: Session = Depends(get_session),
) -> dict:
    w = Warrior(
        race=warrior.race,
        name=warrior.name,
        level=warrior.level,
        profession_id=warrior.profession_id,
    )
    session.add(w)
    session.commit()
    session.refresh(w)
    for sid in warrior.skill_ids:
        sk = session.get(Skill, sid)
        if sk is None:
            raise HTTPException(status_code=400, detail="skill not found")
        session.add(SkillWarriorLink(warrior_id=w.id, skill_id=sid))
    session.commit()
    return {"status": 200, "data": _warrior_response(session, w.id)}


@app.patch("/warrior/{warrior_id}", response_model=WarriorResponse)
def warrior_update(
    warrior_id: int,
    warrior: WarriorPatch,
    session: Session = Depends(get_session),
) -> WarriorResponse:
    db_warrior = session.get(Warrior, warrior_id)
    if db_warrior is None:
        raise HTTPException(status_code=404, detail="Warrior not found")
    data = warrior.model_dump(exclude_unset=True)
    skill_ids = data.pop("skill_ids", None)
    for key, value in data.items():
        setattr(db_warrior, key, value)
    if skill_ids is not None:
        links = session.exec(
            select(SkillWarriorLink).where(SkillWarriorLink.warrior_id == warrior_id)
        ).all()
        for link in links:
            session.delete(link)
        for sid in skill_ids:
            sk = session.get(Skill, sid)
            if sk is None:
                raise HTTPException(status_code=400, detail="skill not found")
            session.add(SkillWarriorLink(warrior_id=warrior_id, skill_id=sid))
    session.add(db_warrior)
    session.commit()
    session.refresh(db_warrior)
    return _warrior_response(session, warrior_id)


@app.delete("/warrior/delete/{warrior_id}")
def warrior_delete(warrior_id: int, session: Session = Depends(get_session)) -> dict:
    warrior = session.get(Warrior, warrior_id)
    if warrior is None:
        raise HTTPException(status_code=404, detail="Warrior not found")
    session.delete(warrior)
    session.commit()
    return {"ok": True}


@app.get("/professions_list", response_model=list[Profession])
def professions_list(session: Session = Depends(get_session)) -> list[Profession]:
    return list(session.exec(select(Profession)).all())


@app.get("/profession/{profession_id}", response_model=Profession)
def profession_get(profession_id: int, session: Session = Depends(get_session)) -> Profession:
    p = session.get(Profession, profession_id)
    if p is None:
        raise HTTPException(status_code=404, detail="profession not found")
    return p


@app.post("/profession")
def profession_create(
    prof: ProfessionDefault,
    session: Session = Depends(get_session),
) -> dict:
    p = Profession(**prof.model_dump())
    session.add(p)
    session.commit()
    session.refresh(p)
    return {"status": 200, "data": p}


@app.patch("/profession/{profession_id}", response_model=Profession)
def profession_update(
    profession_id: int,
    prof: ProfessionPatch,
    session: Session = Depends(get_session),
) -> Profession:
    db_prof = session.get(Profession, profession_id)
    if db_prof is None:
        raise HTTPException(status_code=404, detail="profession not found")
    data = prof.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(db_prof, key, value)
    session.add(db_prof)
    session.commit()
    session.refresh(db_prof)
    return db_prof


@app.delete("/profession/delete/{profession_id}")
def profession_delete(profession_id: int, session: Session = Depends(get_session)) -> dict:
    p = session.get(Profession, profession_id)
    if p is None:
        raise HTTPException(status_code=404, detail="profession not found")
    if session.exec(select(Warrior).where(Warrior.profession_id == profession_id)).first() is not None:
        raise HTTPException(status_code=409, detail="profession in use")
    session.delete(p)
    session.commit()
    return {"ok": True}


@app.get("/skills_list", response_model=list[Skill])
def skills_list(session: Session = Depends(get_session)) -> list[Skill]:
    return list(session.exec(select(Skill)).all())


@app.get("/skill/{skill_id}", response_model=Skill)
def skill_get(skill_id: int, session: Session = Depends(get_session)) -> Skill:
    s = session.get(Skill, skill_id)
    if s is None:
        raise HTTPException(status_code=404, detail="skill not found")
    return s


@app.post("/skill")
def skill_create(
    body: SkillDefault,
    session: Session = Depends(get_session),
) -> dict:
    s = Skill(**body.model_dump())
    session.add(s)
    session.commit()
    session.refresh(s)
    return {"status": 200, "data": s}


@app.patch("/skill/{skill_id}", response_model=Skill)
def skill_update(
    skill_id: int,
    body: SkillPatch,
    session: Session = Depends(get_session),
) -> Skill:
    db_skill = session.get(Skill, skill_id)
    if db_skill is None:
        raise HTTPException(status_code=404, detail="skill not found")
    data = body.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(db_skill, key, value)
    session.add(db_skill)
    session.commit()
    session.refresh(db_skill)
    return db_skill


@app.delete("/skill/delete/{skill_id}")
def skill_delete(skill_id: int, session: Session = Depends(get_session)) -> dict:
    s = session.get(Skill, skill_id)
    if s is None:
        raise HTTPException(status_code=404, detail="skill not found")
    session.delete(s)
    session.commit()
    return {"ok": True}
