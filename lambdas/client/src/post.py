import json
from uuid import uuid4

from common.exceptions import BadRequest
from common.verb_handler import VerbHandler
from models import CreateClienteRequest, CreateClienteResponse


class PostHandler(VerbHandler):
  """Handler para POST /clientes."""

  def validate(self):
    try:
      body = json.loads(self.event.get("body") or "{}")
      self.request = CreateClienteRequest.model_validate(body)
    except Exception as error:
      raise BadRequest(detail=f"Parâmetros inválidos: {error}") from error

  def handle(self):
    # TODO: persistir no banco e montar mutation Pipefy (createCard)
    return CreateClienteResponse(
      id=uuid4(),
      cliente_nome=self.request.cliente_nome,
      cliente_email=self.request.cliente_email,
      tipo_solicitacao=self.request.tipo_solicitacao,
      valor_patrimonio=self.request.valor_patrimonio,
    )
