import pytest
import sys
from pathlib import Path

# Adicionar o diretório src ao path
sys.path.insert(0, str(Path(__file__).parent.parent / "lambdas" / "client" / "src"))
sys.path.insert(0, str(Path(__file__).parent.parent / "layer" / "python"))

from models import CreateClienteRequest, CreateClienteResponse
from service import ClienteService


class TestClientCreation:
    """Testes para criação de cliente."""

    def test_create_cliente_with_valid_payload(self, db_connection, mock_pipefy_client):
        """Testa criação de cliente com payload válido e salvamento no banco."""

        # Configurar mock
        mock_pipefy_client.simulate_create_card.return_value = {
            "simulated": True,
            "card_id": "card_sim_123"
        }

        # Criar request
        request = CreateClienteRequest(
            cliente_nome="João Silva",
            cliente_email="joao.silva@example.com",
            tipo_solicitacao="Abertura de Conta",
            valor_patrimonio=150000,
        )

        # Executar service
        service = ClienteService()
        response = service.create(request)

        # Validar response
        assert isinstance(response, CreateClienteResponse)
        assert response.cliente_nome == "João Silva"
        assert response.cliente_email == "joao.silva@example.com"
        assert response.tipo_solicitacao == "Abertura de Conta"
        assert response.valor_patrimonio == 150000
        assert response.status == "Aguardando Análise"

        # Validar que foi chamado o Pipefy
        mock_pipefy_client.simulate_create_card.assert_called_once()

        # Validar estado do banco (query)
        cursor = db_connection.cursor()
        cursor.execute(
            """
            SELECT p.id, p.name, p.request_type, p.net_worth, c.value as email
            FROM person p
            INNER JOIN contact c ON c.person_id = p.id
            INNER JOIN contact_type ct ON ct.id = c.contact_type_id
            WHERE p.id = ? AND ct.code = ?
            """,
            (response.id, "EMAIL")
        )
        result = cursor.fetchone()

        assert result is not None
        assert result["name"] == "João Silva"
        assert result["request_type"] == "Abertura de Conta"
        assert result["net_worth"] == 150000
        assert result["email"] == "joao.silva@example.com"

        # Validar status no banco
        cursor.execute(
            """
            SELECT pst.code
            FROM person_status ps
            INNER JOIN person_status_type pst ON pst.id = ps.person_status_type_id
            WHERE ps.person_id = ? AND pst.code = ?
            """,
            (response.id, "AGUARDANDO_ANALISE")
        )
        status_result = cursor.fetchone()
        assert status_result is not None
        assert status_result["code"] == "AGUARDANDO_ANALISE"

    def test_create_cliente_with_high_patrimonio(self, db_connection, mock_pipefy_client):
        """Testa criação de cliente com patrimônio alto."""

        # Configurar mock
        mock_pipefy_client.simulate_create_card.return_value = {
            "simulated": True,
            "card_id": "card_sim_456"
        }

        # Criar request com patrimônio alto
        request = CreateClienteRequest(
            cliente_nome="Maria Santos",
            cliente_email="maria.santos@example.com",
            tipo_solicitacao="Investimento",
            valor_patrimonio=250000,
        )

        # Executar service
        service = ClienteService()
        response = service.create(request)

        # Validar response
        assert response.valor_patrimonio == 250000

        # Validar estado do banco
        cursor = db_connection.cursor()
        cursor.execute(
            "SELECT net_worth FROM person WHERE id = ?",
            (response.id,)
        )
        result = cursor.fetchone()
        assert result["net_worth"] == 250000
