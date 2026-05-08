from collections.abc import Sequence

from time_manager_lab3.domain.models import ParsedPage
from time_manager_lab3.infra.parser_client import ParserClient
from time_manager_lab3.infra.persistence.models import ParsedPageOrm
from time_manager_lab3.infra.persistence.repository import ParsedPageRepository
from time_manager_lab3.infra.tasks import parse_url_task


class ApiUseCases:
    def __init__(self, repository: ParsedPageRepository, parser_client: ParserClient) -> None:
        self.repository = repository
        self.parser_client = parser_client

    def parse_direct(self, url: str) -> ParsedPage:
        return self.parser_client.parse(url)

    def parse_queued(self, url: str) -> str:
        task = parse_url_task.delay(url)
        return str(task.id)

    def list_pages(self) -> Sequence[ParsedPageOrm]:
        return self.repository.list_recent()
