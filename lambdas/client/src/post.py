import json

from common.exceptions import BadRequest
from common.verb_handler import VerbHandler
from models import CreateClienteRequest
from service import ClienteService


class PostHandler(VerbHandler):
    """Handler para POST /clientes."""

    def validate(self):
        try:
            body = json.loads(self.event.get("body") or "{}")
            self.request = CreateClienteRequest.model_validate(body)
        except Exception as error:
            raise BadRequest(detail=f"Parâmetros inválidos: {error}") from error

    def handle(self):
        return ClienteService().create(self.request)
