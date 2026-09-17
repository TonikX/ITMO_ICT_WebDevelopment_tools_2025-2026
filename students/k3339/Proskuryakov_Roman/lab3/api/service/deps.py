from typing import Annotated

from fastapi import Depends

from app.api.deps import provide

from .repositories import ParsedPageRepository

ParsedPagesDep = Annotated[ParsedPageRepository, Depends(provide(ParsedPageRepository))]
