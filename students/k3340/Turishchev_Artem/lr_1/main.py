from typing import List

from fastapi import FastAPI, HTTPException

from db import temp_hackathons, temp_organizers
from models import (
    Hackathon,
    HackathonResponse,
    MessageResponse,
    Organizer,
    OrganizerResponse,
    Task,
    TaskResponse,
)

app = FastAPI(title="Hackathon Management API - Practice 1")


@app.get("/")
def hello() -> str:
    return "Hackathon Management API"


@app.get("/hackathons")
def hackathons_list() -> List[Hackathon]:
    return temp_hackathons


@app.get("/hackathons/{hackathon_id}")
def hackathon_get(hackathon_id: int) -> Hackathon:
    for hackathon in temp_hackathons:
        if hackathon.get("id") == hackathon_id:
            return hackathon
    raise HTTPException(status_code=404, detail="Hackathon not found")


@app.post("/hackathons")
def hackathon_create(hackathon: Hackathon) -> HackathonResponse:
    if any(item.get("id") == hackathon.id for item in temp_hackathons):
        raise HTTPException(status_code=409, detail="Hackathon with this id already exists")

    hackathon_to_append = hackathon.model_dump()
    temp_hackathons.append(hackathon_to_append)
    return {"status": 200, "data": hackathon}


@app.put("/hackathons/{hackathon_id}")
def hackathon_update(hackathon_id: int, hackathon: Hackathon) -> Hackathon:
    for index, current_hackathon in enumerate(temp_hackathons):
        if current_hackathon.get("id") == hackathon_id:
            hackathon_to_update = hackathon.model_dump()
            hackathon_to_update["id"] = hackathon_id
            temp_hackathons[index] = hackathon_to_update
            return temp_hackathons[index]

    raise HTTPException(status_code=404, detail="Hackathon not found")


@app.delete("/hackathons/{hackathon_id}")
def hackathon_delete(hackathon_id: int) -> MessageResponse:
    for index, hackathon in enumerate(temp_hackathons):
        if hackathon.get("id") == hackathon_id:
            temp_hackathons.pop(index)
            return {"status": 201, "message": "Hackathon deleted"}

    raise HTTPException(status_code=404, detail="Hackathon not found")


@app.get("/organizers")
def organizers_list() -> List[Organizer]:
    return temp_organizers


@app.get("/organizers/{organizer_id}")
def organizer_get(organizer_id: int) -> Organizer:
    for organizer in temp_organizers:
        if organizer.get("id") == organizer_id:
            return organizer
    raise HTTPException(status_code=404, detail="Organizer not found")


@app.post("/organizers")
def organizer_create(organizer: Organizer) -> OrganizerResponse:
    if any(item.get("id") == organizer.id for item in temp_organizers):
        raise HTTPException(status_code=409, detail="Organizer with this id already exists")

    organizer_to_append = organizer.model_dump()
    temp_organizers.append(organizer_to_append)
    return {"status": 200, "data": organizer}


@app.put("/organizers/{organizer_id}")
def organizer_update(organizer_id: int, organizer: Organizer) -> Organizer:
    for index, current_organizer in enumerate(temp_organizers):
        if current_organizer.get("id") == organizer_id:
            organizer_to_update = organizer.model_dump()
            organizer_to_update["id"] = organizer_id
            temp_organizers[index] = organizer_to_update
            return temp_organizers[index]

    raise HTTPException(status_code=404, detail="Organizer not found")


@app.delete("/organizers/{organizer_id}")
def organizer_delete(organizer_id: int) -> MessageResponse:
    for index, organizer in enumerate(temp_organizers):
        if organizer.get("id") == organizer_id:
            temp_organizers.pop(index)
            return {"status": 201, "message": "Organizer deleted"}

    raise HTTPException(status_code=404, detail="Organizer not found")


@app.get("/hackathons/{hackathon_id}/tasks")
def tasks_list(hackathon_id: int) -> List[Task]:
    hackathon = _find_hackathon(hackathon_id)
    return hackathon.get("tasks", [])


@app.get("/hackathons/{hackathon_id}/tasks/{task_id}")
def task_get(hackathon_id: int, task_id: int) -> Task:
    for task in tasks_list(hackathon_id):
        if task.get("id") == task_id:
            return task

    raise HTTPException(status_code=404, detail="Task not found")


@app.post("/hackathons/{hackathon_id}/tasks")
def task_create(hackathon_id: int, task: Task) -> TaskResponse:
    hackathon = _find_hackathon(hackathon_id)
    tasks = hackathon.setdefault("tasks", [])

    if any(item.get("id") == task.id for item in tasks):
        raise HTTPException(status_code=409, detail="Task with this id already exists")

    task_to_append = task.model_dump()
    tasks.append(task_to_append)
    return {"status": 200, "data": task}


@app.put("/hackathons/{hackathon_id}/tasks/{task_id}")
def task_update(hackathon_id: int, task_id: int, task: Task) -> Task:
    tasks = tasks_list(hackathon_id)

    for index, current_task in enumerate(tasks):
        if current_task.get("id") == task_id:
            task_to_update = task.model_dump()
            task_to_update["id"] = task_id
            tasks[index] = task_to_update
            return tasks[index]

    raise HTTPException(status_code=404, detail="Task not found")


@app.delete("/hackathons/{hackathon_id}/tasks/{task_id}")
def task_delete(hackathon_id: int, task_id: int) -> MessageResponse:
    tasks = tasks_list(hackathon_id)

    for index, task in enumerate(tasks):
        if task.get("id") == task_id:
            tasks.pop(index)
            return {"status": 201, "message": "Task deleted"}

    raise HTTPException(status_code=404, detail="Task not found")


def _find_hackathon(hackathon_id: int) -> dict:
    for hackathon in temp_hackathons:
        if hackathon.get("id") == hackathon_id:
            return hackathon

    raise HTTPException(status_code=404, detail="Hackathon not found")
