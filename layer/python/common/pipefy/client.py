import json
import logging
import os
import uuid

from .mutations import (
    CREATE_CARD_MUTATION,
    UPDATE_CARD_FIELD_MUTATION,
    build_create_card_variables,
    build_update_card_field_variables,
)

logger = logging.getLogger(__name__)


class PipefyClient:
    def __init__(self) -> None:
        self.pipe_id = int(os.getenv("PIPEFY_PIPE_ID", "0"))
        self.field_cliente_nome = os.getenv("PIPEFY_FIELD_CLIENTE_NOME", "cliente_nome")
        self.field_cliente_email = os.getenv("PIPEFY_FIELD_CLIENTE_EMAIL", "cliente_email")
        self.field_valor_patrimonio = os.getenv(
            "PIPEFY_FIELD_VALOR_PATRIMONIO", "valor_patrimonio"
        )
        self.field_status = os.getenv("PIPEFY_FIELD_STATUS", "status")
        self.field_priority = os.getenv("PIPEFY_FIELD_PRIORITY", "priority")
        self.api_url = os.getenv("PIPEFY_API_URL", "https://api.pipefy.com/graphql")

    def simulate_create_card(
        self,
        cliente_nome: str,
        cliente_email: str,
        valor_patrimonio: int,
    ) -> dict:
        client_mutation_id = str(uuid.uuid4())
        variables = build_create_card_variables(
            pipe_id=self.pipe_id,
            cliente_nome=cliente_nome,
            cliente_email=cliente_email,
            valor_patrimonio=valor_patrimonio,
            field_cliente_nome=self.field_cliente_nome,
            field_cliente_email=self.field_cliente_email,
            field_valor_patrimonio=self.field_valor_patrimonio,
            client_mutation_id=client_mutation_id,
        )
        payload = {
            "query": CREATE_CARD_MUTATION.strip(),
            "variables": variables,
        }
        simulated_card_id = f"card_sim_{uuid.uuid4().hex[:12]}"
        logger.info(
            "Pipefy createCard (simulado) url=%s payload=%s",
            self.api_url,
            json.dumps(payload, ensure_ascii=False),
        )
        return {
            "simulated": True,
            "api_url": self.api_url,
            "payload": payload,
            "card_id": simulated_card_id,
        }

    def simulate_update_card_field(
        self,
        node_id: str,
        status: str,
        priority: str,
    ) -> dict:
        variables = build_update_card_field_variables(
            node_id=node_id,
            field_status=self.field_status,
            field_priority=self.field_priority,
            status_value=status,
            priority_value=priority,
        )
        payload = {
            "query": UPDATE_CARD_FIELD_MUTATION.strip(),
            "variables": variables,
        }
        logger.info(
            "Pipefy updateFieldsValues (simulado) url=%s payload=%s",
            self.api_url,
            json.dumps(payload, ensure_ascii=False),
        )
        return {
            "simulated": True,
            "api_url": self.api_url,
            "payload": payload,
            "node_id": node_id,
        }
