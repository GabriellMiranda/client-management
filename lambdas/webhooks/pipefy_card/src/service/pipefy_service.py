from common.exceptions import Conflict
from common.pipefy import PipefyClient
from lambdas.webhooks.pipefy_card.src.models import CardUpdatedRequest, CardUpdatedResponse
from lambdas.webhooks.pipefy_card.src.repository import PipefyRepository


class PipefyService:
    def __init__(self) -> None:
        self.repository = PipefyRepository()
        self.pipefy = PipefyClient()

    def process_card_updated(self, request: CardUpdatedRequest) -> CardUpdatedResponse:
        # 1. Verificar idempotência
        if self.repository.event_already_processed(request.event_id):
            raise Conflict(detail="Evento já processado")

        # 2. Buscar cliente por e-mail
        person = self.repository.get_person_by_email(str(request.cliente_email))

        # 3. Calcular prioridade baseada no patrimônio
        priority = self.repository.calculate_priority(person["net_worth"])

        # 4. Atualizar status e prioridade no banco local
        self.repository.update_person_status_and_priority(person["id"], priority)

        # 5. Simular atualização do card no Pipefy
        self.pipefy.simulate_update_card_field(
            node_id=request.card_id,
            status="Processado",
            priority=priority,
        )

        # 6. Registrar evento como processado
        self.repository.register_event(request.event_id)

        return CardUpdatedResponse(
            message="Card atualizado com sucesso",
            event_id=request.event_id,
            cliente_email=request.cliente_email,
            prioridade=priority,
            status="Processado",
        )
