from typing import List

from fastapi import Depends, FastAPI, HTTPException
from sqlmodel import Session, select

from database import get_session, init_db
from models import (
    Hackathon,
    HackathonCreate,
    HackathonRead,
    HackathonReadWithRelations,
    HackathonUpdate,
    MessageResponse,
    Task,
    TaskCreate,
    TaskRead,
    TaskUpdate,
    Team,
    TeamCreate,
    TeamMember,
    TeamMemberCreate,
    TeamMemberRead,
    TeamMemberReadWithUser,
    TeamMemberUpdate,
    TeamRead,
    TeamReadWithMembers,
    TeamUpdate,
    User,
    UserCreate,
    UserRead,
    UserReadWithTeams,
    UserUpdate,
)

app = FastAPI(title="Hackathon Management API - Practice 2")


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.get("/")
def hello() -> str:
    return "Hackathon Management API"


@app.post("/users", response_model=UserRead)
def user_create(user: UserCreate, session: Session = Depends(get_session)) -> User:
    db_user = User.model_validate(user)
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user


@app.get("/users", response_model=List[UserReadWithTeams])
def users_list(session: Session = Depends(get_session)) -> List[User]:
    return list(session.exec(select(User)).all())


@app.get("/users/{user_id}", response_model=UserReadWithTeams)
def user_get(user_id: int, session: Session = Depends(get_session)) -> User:
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@app.patch("/users/{user_id}", response_model=UserRead)
def user_update(user_id: int, user: UserUpdate, session: Session = Depends(get_session)) -> User:
    db_user = session.get(User, user_id)
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")

    user_data = user.model_dump(exclude_unset=True)
    for key, value in user_data.items():
        setattr(db_user, key, value)

    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user


@app.delete("/users/{user_id}", response_model=MessageResponse)
def user_delete(user_id: int, session: Session = Depends(get_session)) -> MessageResponse:
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    session.delete(user)
    session.commit()
    return MessageResponse(status=200, message="User deleted")


@app.post("/hackathons", response_model=HackathonRead)
def hackathon_create(
    hackathon: HackathonCreate,
    session: Session = Depends(get_session),
) -> Hackathon:
    if hackathon.organizer_id and not session.get(User, hackathon.organizer_id):
        raise HTTPException(status_code=404, detail="Organizer not found")

    db_hackathon = Hackathon.model_validate(hackathon)
    session.add(db_hackathon)
    session.commit()
    session.refresh(db_hackathon)
    return db_hackathon


@app.get("/hackathons", response_model=List[HackathonRead])
def hackathons_list(session: Session = Depends(get_session)) -> List[Hackathon]:
    return list(session.exec(select(Hackathon)).all())


@app.get("/hackathons/{hackathon_id}", response_model=HackathonReadWithRelations)
def hackathon_get(hackathon_id: int, session: Session = Depends(get_session)) -> Hackathon:
    hackathon = session.get(Hackathon, hackathon_id)
    if not hackathon:
        raise HTTPException(status_code=404, detail="Hackathon not found")
    return hackathon


@app.patch("/hackathons/{hackathon_id}", response_model=HackathonRead)
def hackathon_update(
    hackathon_id: int,
    hackathon: HackathonUpdate,
    session: Session = Depends(get_session),
) -> Hackathon:
    db_hackathon = session.get(Hackathon, hackathon_id)
    if not db_hackathon:
        raise HTTPException(status_code=404, detail="Hackathon not found")

    hackathon_data = hackathon.model_dump(exclude_unset=True)
    for key, value in hackathon_data.items():
        setattr(db_hackathon, key, value)

    session.add(db_hackathon)
    session.commit()
    session.refresh(db_hackathon)
    return db_hackathon


@app.delete("/hackathons/{hackathon_id}", response_model=MessageResponse)
def hackathon_delete(
    hackathon_id: int,
    session: Session = Depends(get_session),
) -> MessageResponse:
    hackathon = session.get(Hackathon, hackathon_id)
    if not hackathon:
        raise HTTPException(status_code=404, detail="Hackathon not found")

    session.delete(hackathon)
    session.commit()
    return MessageResponse(status=200, message="Hackathon deleted")


@app.post("/hackathons/{hackathon_id}/tasks", response_model=TaskRead)
def task_create(
    hackathon_id: int,
    task: TaskCreate,
    session: Session = Depends(get_session),
) -> Task:
    if not session.get(Hackathon, hackathon_id):
        raise HTTPException(status_code=404, detail="Hackathon not found")

    db_task = Task.model_validate(task, update={"hackathon_id": hackathon_id})
    session.add(db_task)
    session.commit()
    session.refresh(db_task)
    return db_task


@app.get("/hackathons/{hackathon_id}/tasks", response_model=List[TaskRead])
def tasks_list(hackathon_id: int, session: Session = Depends(get_session)) -> List[Task]:
    statement = select(Task).where(Task.hackathon_id == hackathon_id)
    return list(session.exec(statement).all())


@app.get("/tasks/{task_id}", response_model=TaskRead)
def task_get(task_id: int, session: Session = Depends(get_session)) -> Task:
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.patch("/tasks/{task_id}", response_model=TaskRead)
def task_update(
    task_id: int,
    task: TaskUpdate,
    session: Session = Depends(get_session),
) -> Task:
    db_task = session.get(Task, task_id)
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")

    task_data = task.model_dump(exclude_unset=True)
    for key, value in task_data.items():
        setattr(db_task, key, value)

    session.add(db_task)
    session.commit()
    session.refresh(db_task)
    return db_task


@app.delete("/tasks/{task_id}", response_model=MessageResponse)
def task_delete(task_id: int, session: Session = Depends(get_session)) -> MessageResponse:
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    session.delete(task)
    session.commit()
    return MessageResponse(status=200, message="Task deleted")


@app.post("/hackathons/{hackathon_id}/teams", response_model=TeamRead)
def team_create(
    hackathon_id: int,
    team: TeamCreate,
    session: Session = Depends(get_session),
) -> Team:
    if not session.get(Hackathon, hackathon_id):
        raise HTTPException(status_code=404, detail="Hackathon not found")

    db_team = Team.model_validate(team, update={"hackathon_id": hackathon_id})
    session.add(db_team)
    session.commit()
    session.refresh(db_team)
    return db_team


@app.get("/hackathons/{hackathon_id}/teams", response_model=List[TeamReadWithMembers])
def teams_list(hackathon_id: int, session: Session = Depends(get_session)) -> List[Team]:
    statement = select(Team).where(Team.hackathon_id == hackathon_id)
    return list(session.exec(statement).all())


@app.get("/teams/{team_id}", response_model=TeamReadWithMembers)
def team_get(team_id: int, session: Session = Depends(get_session)) -> Team:
    team = session.get(Team, team_id)
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    return team


@app.patch("/teams/{team_id}", response_model=TeamRead)
def team_update(
    team_id: int,
    team: TeamUpdate,
    session: Session = Depends(get_session),
) -> Team:
    db_team = session.get(Team, team_id)
    if not db_team:
        raise HTTPException(status_code=404, detail="Team not found")

    team_data = team.model_dump(exclude_unset=True)
    for key, value in team_data.items():
        setattr(db_team, key, value)

    session.add(db_team)
    session.commit()
    session.refresh(db_team)
    return db_team


@app.delete("/teams/{team_id}", response_model=MessageResponse)
def team_delete(team_id: int, session: Session = Depends(get_session)) -> MessageResponse:
    team = session.get(Team, team_id)
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")

    session.delete(team)
    session.commit()
    return MessageResponse(status=200, message="Team deleted")


@app.post("/teams/{team_id}/members", response_model=TeamMemberRead)
def team_member_create(
    team_id: int,
    member: TeamMemberCreate,
    session: Session = Depends(get_session),
) -> TeamMember:
    if not session.get(Team, team_id):
        raise HTTPException(status_code=404, detail="Team not found")
    if not session.get(User, member.user_id):
        raise HTTPException(status_code=404, detail="User not found")

    db_member = TeamMember.model_validate(member, update={"team_id": team_id})
    session.add(db_member)
    session.commit()
    session.refresh(db_member)
    return db_member


@app.get("/teams/{team_id}/members", response_model=List[TeamMemberReadWithUser])
def team_members_list(
    team_id: int,
    session: Session = Depends(get_session),
) -> List[TeamMember]:
    if not session.get(Team, team_id):
        raise HTTPException(status_code=404, detail="Team not found")

    statement = select(TeamMember).where(TeamMember.team_id == team_id)
    return list(session.exec(statement).all())


@app.patch("/teams/{team_id}/members/{user_id}", response_model=TeamMemberRead)
def team_member_update(
    team_id: int,
    user_id: int,
    member: TeamMemberUpdate,
    session: Session = Depends(get_session),
) -> TeamMember:
    db_member = session.get(TeamMember, (user_id, team_id))
    if not db_member:
        raise HTTPException(status_code=404, detail="Team member not found")

    member_data = member.model_dump(exclude_unset=True)
    for key, value in member_data.items():
        setattr(db_member, key, value)

    session.add(db_member)
    session.commit()
    session.refresh(db_member)
    return db_member


@app.delete("/teams/{team_id}/members/{user_id}", response_model=MessageResponse)
def team_member_delete(
    team_id: int,
    user_id: int,
    session: Session = Depends(get_session),
) -> MessageResponse:
    member = session.get(TeamMember, (user_id, team_id))
    if not member:
        raise HTTPException(status_code=404, detail="Team member not found")

    session.delete(member)
    session.commit()
    return MessageResponse(status=200, message="Team member deleted")
