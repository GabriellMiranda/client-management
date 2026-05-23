import json

from common.exceptions import BadRequest
from common.verb_handler import VerbHandler
from models import CardUpdatedRequest
from service import PipefyService


class PostHandler(VerbHandler):
    """Handler para POST /webhooks/pipefy/card-updated."""

    def validate(self):
        try:
            body = json.loads(self.event.get("body") or "{}")
            self.request = CardUpdatedRequest.model_validate(body)
        except Exception as error:
            raise BadRequest(detail=f"Parâmetros inválidos: {error}") from error

    def handle(self):
        return PipefyService().process_card_updated(self.request)