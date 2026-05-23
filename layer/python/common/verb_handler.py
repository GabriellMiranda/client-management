from http import HTTPStatus
from typing import Any, ClassVar

from .resource import BaseResource

_DEFAULT_SUCCESS_STATUS: dict[str, HTTPStatus] = {
    "GET": HTTPStatus.OK,
    "HEAD": HTTPStatus.OK,
    "POST": HTTPStatus.CREATED,
    "PUT": HTTPStatus.OK,
    "PATCH": HTTPStatus.OK,
    "DELETE": HTTPStatus.NO_CONTENT,
}


class VerbHandler:
    """
    Handler por verbo HTTP (POST, GET, etc.).

    Fluxo: validate() → handle() → resposta JSON via resource.
    Status de sucesso derivado do método HTTP (HTTPStatus); sobrescreva `http_status` se necessário.
    """

    http_status: ClassVar[HTTPStatus | None] = None

    def __init__(self, resource: BaseResource):
        self.resource = resource
        self.event = resource.event
        self.context = resource.context

    def get_http_status(self) -> HTTPStatus:
        if self.http_status is not None:
            return self.http_status
        method = self.resource.get_http_method()
        return _DEFAULT_SUCCESS_STATUS.get(method, HTTPStatus.OK)

    def execute(self) -> dict[str, Any]:
        self.validate()
        result = self.handle()
        status = self.get_http_status()
        body = None if status == HTTPStatus.NO_CONTENT else result
        return self.resource.json_response(body, status_code=status.value)

    def validate(self) -> None:
        """Valida e prepara dados do event (body, path, query)."""
        raise NotImplementedError

    def handle(self) -> Any:
        """Executa a regra de negócio e retorna o payload da resposta."""
        raise NotImplementedError
