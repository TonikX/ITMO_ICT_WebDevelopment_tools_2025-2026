from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from time_manager_lab3.application.use_cases import ApiUseCases
from time_manager_lab3.infra.parser_client import ParserClient
from time_manager_lab3.infra.persistence.database import get_session
from time_manager_lab3.infra.persistence.repository import ParsedPageRepository


def get_use_cases(session: Annotated[Session, Depends(get_session)]) -> ApiUseCases:
    return ApiUseCases(ParsedPageRepository(session), ParserClient())
