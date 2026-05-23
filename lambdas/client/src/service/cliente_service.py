from common.pipefy import PipefyClient
from models import CreateClienteRequest, CreateClienteResponse
from repository import PersonRepository


class ClienteService:
    def __init__(self) -> None:
        self.repository = PersonRepository()
        self.pipefy = PipefyClient()

    def create(self, request: CreateClienteRequest) -> CreateClienteResponse:
        person_id, status = self.repository.create_cliente(request)
        self.pipefy.simulate_create_card(
            cliente_nome=request.cliente_nome,
            cliente_email=str(request.cliente_email),
            valor_patrimonio=request.valor_patrimonio,
        )
        return CreateClienteResponse(
            id=person_id,
            cliente_nome=request.cliente_nome,
            cliente_email=request.cliente_email,
            tipo_solicitacao=request.tipo_solicitacao,
            valor_patrimonio=request.valor_patrimonio,
            status=status,
        )
