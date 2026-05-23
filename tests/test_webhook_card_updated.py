import pytest
import sys
from pathlib import Path
from unittest.mock import Mock, patch

# Adicionar o diretório src ao path
sys.path.insert(0, str(Path(__file__).parent.parent / "lambdas" / "webhooks" / "pipefy_card" / "src"))
sys.path.insert(0, str(Path(__file__).parent.parent / "layer" / "python"))

# Import explícito para evitar conflito com models do client
import lambdas.webhooks.pipefy_card.src.models as models
import lambdas.webhooks.pipefy_card.src.service as pipefy_service
from common.exceptions import Conflict


class TestWebhookCardUpdated:
    """Testes para webhook de atualização de card."""

    def test_process_webhook_with_high_patrimonio(self, db_connection):
        """Testa processamento do webhook com patrimônio alto (prioridade_alta)."""

        # Criar cliente com patrimônio alto no banco
        cursor = db_connection.cursor()
        cursor.execute(
            """
            INSERT INTO person (name, request_type, net_worth)
            VALUES (?, ?, ?)
            """,
            ("João Silva", "Abertura de Conta", 250000)
        )
        person_id = cursor.lastrowid

        cursor.execute(
            """
            INSERT INTO contact (person_id, contact_type_id, value)
            SELECT ?, ct.id, ?
            FROM contact_type ct
            WHERE ct.code = ?
            """,
            (person_id, "joao.silva@example.com", "EMAIL")
        )

        cursor.execute(
            """
            INSERT INTO person_status (person_id, person_status_type_id)
            SELECT ?, pst.id
            FROM person_status_type pst
            WHERE pst.code = ?
            """,
            (person_id, "AGUARDANDO_ANALISE")
        )
        db_connection.commit()

        # Criar request do webhook
        request = models.CardUpdatedRequest(
            event_id="evt_123",
            card_id="card_456",
            cliente_email="joao.silva@example.com",
            timestamp="2026-05-18T12:00:00Z"
        )

        # Mock do PipefyClient
        with patch('lambdas.webhooks.pipefy_card.src.service.pipefy_service.PipefyClient') as mock_pipefy:
            mock_pipefy_instance = Mock()
            mock_pipefy.return_value = mock_pipefy_instance
            mock_pipefy_instance.simulate_update_card_field.return_value = {
                "simulated": True,
                "node_id": "card_456"
            }

            # Executar service
            svc = pipefy_service.PipefyService()
            response = svc.process_card_updated(request)

        # Validar response
        assert isinstance(response, models.CardUpdatedResponse)
        assert response.message == "Card atualizado com sucesso"
        assert response.event_id == "evt_123"
        assert response.cliente_email == "joao.silva@example.com"
        assert response.prioridade == "prioridade_alta"
        assert response.status == "Processado"

        # Validar que foi chamado o Pipefy
        mock_pipefy_instance.simulate_update_card_field.assert_called_once_with(
            node_id="card_456",
            status="Processado",
            priority="prioridade_alta"
        )

        # Validar estado do banco (query)
        cursor = db_connection.cursor()
        cursor.execute(
            "SELECT priority FROM person WHERE id = ?",
            (person_id,)
        )
        result = cursor.fetchone()
        assert result["priority"] == "prioridade_alta"

        # Validar status no banco
        cursor.execute(
            """
            SELECT pst.code
            FROM person_status ps
            INNER JOIN person_status_type pst ON pst.id = ps.person_status_type_id
            WHERE ps.person_id = ? AND pst.code = ?
            """,
            (person_id, "PROCESSADO")
        )
        status_result = cursor.fetchone()
        assert status_result is not None
        assert status_result["code"] == "PROCESSADO"

        # Validar evento registrado
        cursor.execute(
            "SELECT event_id FROM webhook_event WHERE event_id = ?",
            ("evt_123",)
        )
        event_result = cursor.fetchone()
        assert event_result is not None
        assert event_result["event_id"] == "evt_123"

    def test_process_webhook_with_low_patrimonio(self, db_connection):
        """Testa processamento do webhook com patrimônio baixo (prioridade_normal)."""

        # Criar cliente com patrimônio baixo
        cursor = db_connection.cursor()
        cursor.execute(
            """
            INSERT INTO person (name, request_type, net_worth)
            VALUES (?, ?, ?)
            """,
            ("Maria Santos", "Abertura de Conta", 150000)
        )
        person_id = cursor.lastrowid

        cursor.execute(
            """
            INSERT INTO contact (person_id, contact_type_id, value)
            SELECT ?, ct.id, ?
            FROM contact_type ct
            WHERE ct.code = ?
            """,
            (person_id, "maria.santos@example.com", "EMAIL")
        )

        cursor.execute(
            """
            INSERT INTO person_status (person_id, person_status_type_id)
            SELECT ?, pst.id
            FROM person_status_type pst
            WHERE pst.code = ?
            """,
            (person_id, "AGUARDANDO_ANALISE")
        )
        db_connection.commit()

        # Criar request
        request = models.CardUpdatedRequest(
            event_id="evt_456",
            card_id="card_789",
            cliente_email="maria.santos@example.com",
            timestamp="2026-05-18T12:00:00Z"
        )

        # Mock do PipefyClient
        with patch('lambdas.webhooks.pipefy_card.src.service.pipefy_service.PipefyClient') as mock_pipefy:
            mock_pipefy_instance = Mock()
            mock_pipefy.return_value = mock_pipefy_instance
            mock_pipefy_instance.simulate_update_card_field.return_value = {
                "simulated": True,
                "node_id": "card_789"
            }

            # Executar service
            svc = pipefy_service.PipefyService()
            response = svc.process_card_updated(request)

        # Validar response
        assert response.prioridade == "prioridade_normal"

        # Validar estado do banco
        cursor = db_connection.cursor()
        cursor.execute(
            "SELECT priority FROM person WHERE id = ?",
            (person_id,)
        )
        result = cursor.fetchone()
        assert result["priority"] == "prioridade_normal"

    def test_block_duplicate_event_id(self, db_connection):
        """Testa bloqueio de processamento caso o event_id seja duplicado."""

        # Criar cliente
        cursor = db_connection.cursor()
        cursor.execute(
            """
            INSERT INTO person (name, request_type, net_worth)
            VALUES (?, ?, ?)
            """,
            ("Pedro Costa", "Investimento", 300000)
        )
        person_id = cursor.lastrowid

        cursor.execute(
            """
            INSERT INTO contact (person_id, contact_type_id, value)
            SELECT ?, ct.id, ?
            FROM contact_type ct
            WHERE ct.code = ?
            """,
            (person_id, "pedro.costa@example.com", "EMAIL")
        )
        db_connection.commit()

        # Registrar evento pela primeira vez
        cursor.execute(
            """
            INSERT INTO webhook_event (event_id)
            VALUES (?)
            """,
            ("evt_duplicate_123",)
        )
        db_connection.commit()

        # Tentar processar o mesmo evento novamente
        request = models.CardUpdatedRequest(
            event_id="evt_duplicate_123",
            card_id="card_999",
            cliente_email="pedro.costa@example.com",
            timestamp="2026-05-18T12:00:00Z"
        )

        # Mock do PipefyClient
        with patch('lambdas.webhooks.pipefy_card.src.service.pipefy_service.PipefyClient') as mock_pipefy:
            mock_pipefy_instance = Mock()
            mock_pipefy.return_value = mock_pipefy_instance

            # Executar service - deve lançar Conflict
            svc = pipefy_service.PipefyService()
            with pytest.raises(Conflict) as exc_info:
                svc.process_card_updated(request)

            assert "Evento já processado" in str(exc_info.value.detail)

            # Validar que NÃO foi chamado o Pipefy
            mock_pipefy_instance.simulate_update_card_field.assert_not_called()

    def test_process_webhook_boundary_case(self, db_connection):
        """Testa caso de borda: patrimônio exatamente 200.000."""

        # Criar cliente com patrimônio exatamente 200.000
        cursor = db_connection.cursor()
        cursor.execute(
            """
            INSERT INTO person (name, request_type, net_worth)
            VALUES (?, ?, ?)
            """,
            ("Ana Lima", "Investimento", 200000)
        )
        person_id = cursor.lastrowid

        cursor.execute(
            """
            INSERT INTO contact (person_id, contact_type_id, value)
            SELECT ?, ct.id, ?
            FROM contact_type ct
            WHERE ct.code = ?
            """,
            (person_id, "ana.lima@example.com", "EMAIL")
        )

        cursor.execute(
            """
            INSERT INTO person_status (person_id, person_status_type_id)
            SELECT ?, pst.id
            FROM person_status_type pst
            WHERE pst.code = ?
            """,
            (person_id, "AGUARDANDO_ANALISE")
        )
        db_connection.commit()

        # Criar request
        request = models.CardUpdatedRequest(
            event_id="evt_boundary",
            card_id="card_boundary",
            cliente_email="ana.lima@example.com",
            timestamp="2026-05-18T12:00:00Z"
        )

        # Mock do PipefyClient
        with patch('lambdas.webhooks.pipefy_card.src.service.pipefy_service.PipefyClient') as mock_pipefy:
            mock_pipefy_instance = Mock()
            mock_pipefy.return_value = mock_pipefy_instance
            mock_pipefy_instance.simulate_update_card_field.return_value = {
                "simulated": True,
                "node_id": "card_boundary"
            }

            # Executar service
            svc = pipefy_service.PipefyService()
            response = svc.process_card_updated(request)

        # Validar response - deve ser prioridade_alta pois é >= 200.000
        assert response.prioridade == "prioridade_alta"

        # Validar estado do banco
        cursor = db_connection.cursor()
        cursor.execute(
            "SELECT priority FROM person WHERE id = ?",
            (person_id,)
        )
        result = cursor.fetchone()
        assert result["priority"] == "prioridade_alta"
