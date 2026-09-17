from pydantic import BaseModel, ConfigDict


class ReadSchema(BaseModel):
    """Родитель всех ответов API: умеет собираться прямо из ORM-объекта."""

    model_config = ConfigDict(from_attributes=True)
