from enum import StrEnum


class Priority(StrEnum):
    low = "low"
    medium = "medium"
    high = "high"


class TaskStatus(StrEnum):
    planned = "planned"
    in_progress = "in_progress"
    done = "done"
