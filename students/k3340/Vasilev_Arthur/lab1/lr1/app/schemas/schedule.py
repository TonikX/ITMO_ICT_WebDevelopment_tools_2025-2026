from datetime import date, time

from pydantic import BaseModel, Field, model_validator

from app.schemas.task import TaskRead


class ScheduleCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    schedule_date: date
    notes: str | None = None


class ScheduleUpdate(BaseModel):
    title: str | None = None
    schedule_date: date | None = None
    notes: str | None = None


class ScheduleItemCreate(BaseModel):
    task_id: int
    start_time: time
    end_time: time
    order_index: int = 0

    @model_validator(mode="after")
    def validate_interval(self) -> "ScheduleItemCreate":
        if self.end_time <= self.start_time:
            raise ValueError("end_time должен быть позже start_time")
        return self


class ScheduleItemRead(BaseModel):
    id: int
    start_time: time
    end_time: time
    order_index: int
    task_id: int
    schedule_id: int
    task: TaskRead

    model_config = {"from_attributes": True}


class ScheduleRead(BaseModel):
    id: int
    title: str
    schedule_date: date
    notes: str | None
    user_id: int

    model_config = {"from_attributes": True}


class ScheduleReadDetail(ScheduleRead):
    items: list[ScheduleItemRead] = Field(default_factory=list)
