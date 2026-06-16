import taskiq_fastapi
from taskiq_redis import ListQueueBroker, RedisAsyncResultBackend
from taskiq import TaskiqScheduler
from taskiq.schedule_sources import LabelScheduleSource

broker = ListQueueBroker("redis://redis:6379/0")
result_backend = RedisAsyncResultBackend("redis://redis:6379/0")
broker.with_result_backend(result_backend)

scheduler = TaskiqScheduler(
    broker=broker,
    sources=[LabelScheduleSource(broker)],
)

taskiq_fastapi.init(broker, "app.main:app")

import app.tasks