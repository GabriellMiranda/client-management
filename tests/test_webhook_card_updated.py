import pytest
import lambdas.webhooks.pipefy_card.src.models as models
import lambdas.webhooks.pipefy_card.src.service as pipefy_service
from common.exceptions import Conflict
from unittest.mock import Mock, patch


class TestWebhookCardUpdated:

    def test_high_patrimonio(self, db_connection):
        cursor = db_connection.cursor()

        cursor.execute(
            "INSERT INTO person (name, request_type, net_worth) VALUES (?, ?, ?)",
            ("João Silva", "Abertura de Conta", 250000),
        )
        person_id = cursor.lastrowid

        cursor.execute(
            "INSERT INTO contact (person_id, contact_type_id, value) "
            "SELECT ?, ct.id, ? FROM contact_type ct WHERE ct.code = ?",
            (person_id, "joao.silva@example.com", "EMAIL"),
        )

        cursor.execute(
            "INSERT INTO person_status (person_id, person_status_type_id) "
            "SELECT ?, pst.id FROM person_status_type pst WHERE pst.code = ?",
            (person_id, "AGUARDANDO_ANALISE"),
        )
        db_connection.commit()

        request = models.CardUpdatedRequest(
            event_id="evt_123",
            card_id="card_456",
            cliente_email="joao.silva@example.com",
            timestamp="2026-05-18T12:00:00Z",
        )

        with patch(
            "lambdas.webhooks.pipefy_card.src.service.pipefy_service.PipefyClient"
        ) as mock_pipefy:

            instance = Mock()
            mock_pipefy.return_value = instance
            instance.simulate_update_card_field.return_value = {
                "simulated": True,
                "node_id": "card_456",
            }

            svc = pipefy_service.PipefyService()
            response = svc.process_card_updated(request)

        assert response.prioridade == "prioridade_alta"

        instance.simulate_update_card_field.assert_called_once_with(
            node_id="card_456",
            status="Processado",
            priority="prioridade_alta",
        )

    def test_low_patrimonio(self, db_connection):
        cursor = db_connection.cursor()

        cursor.execute(
            "INSERT INTO person (name, request_type, net_worth) VALUES (?, ?, ?)",
            ("Maria Santos", "Abertura de Conta", 150000),
        )
        person_id = cursor.lastrowid

        cursor.execute(
            "INSERT INTO contact (person_id, contact_type_id, value) "
            "SELECT ?, ct.id, ? FROM contact_type ct WHERE ct.code = ?",
            (person_id, "maria.santos@example.com", "EMAIL"),
        )

        db_connection.commit()

        request = models.CardUpdatedRequest(
            event_id="evt_456",
            card_id="card_789",
            cliente_email="maria.santos@example.com",
            timestamp="2026-05-18T12:00:00Z",
        )

        with patch(
            "lambdas.webhooks.pipefy_card.src.service.pipefy_service.PipefyClient"
        ) as mock_pipefy:

            instance = Mock()
            mock_pipefy.return_value = instance
            instance.simulate_update_card_field.return_value = {
                "simulated": True,
                "node_id": "card_789",
            }

            svc = pipefy_service.PipefyService()
            response = svc.process_card_updated(request)

        assert response.prioridade == "prioridade_normal"

    def test_duplicate_event_blocked(self, db_connection):
        cursor = db_connection.cursor()

        cursor.execute(
            "INSERT INTO person (name, request_type, net_worth) VALUES (?, ?, ?)",
            ("Pedro Costa", "Investimento", 300000),
        )
        person_id = cursor.lastrowid

        cursor.execute(
            "INSERT INTO webhook_event (event_id) VALUES (?)",
            ("evt_duplicate_123",),
        )
        db_connection.commit()

        request = models.CardUpdatedRequest(
            event_id="evt_duplicate_123",
            card_id="card_999",
            cliente_email="pedro.costa@example.com",
            timestamp="2026-05-18T12:00:00Z",
        )

        with patch(
            "lambdas.webhooks.pipefy_card.src.service.pipefy_service.PipefyClient"
        ) as mock_pipefy:

            instance = Mock()
            mock_pipefy.return_value = instance

            svc = pipefy_service.PipefyService()

            with pytest.raises(Conflict):
                svc.process_card_updated(request)

            instance.simulate_update_card_field.assert_not_called()

    def test_boundary_case(self, db_connection):
        cursor = db_connection.cursor()

        cursor.execute(
            "INSERT INTO person (name, request_type, net_worth) VALUES (?, ?, ?)",
            ("Ana Lima", "Investimento", 200000),
        )
        person_id = cursor.lastrowid

        cursor.execute(
            "INSERT INTO contact (person_id, contact_type_id, value) "
            "SELECT ?, ct.id, ? FROM contact_type ct WHERE ct.code = ?",
            (person_id, "ana.lima@example.com", "EMAIL"),
        )

        db_connection.commit()

        request = models.CardUpdatedRequest(
            event_id="evt_boundary",
            card_id="card_boundary",
            cliente_email="ana.lima@example.com",
            timestamp="2026-05-18T12:00:00Z",
        )

        with patch(
            "lambdas.webhooks.pipefy_card.src.service.pipefy_service.PipefyClient"
        ) as mock_pipefy:

            instance = Mock()
            mock_pipefy.return_value = instance
            instance.simulate_update_card_field.return_value = {
                "simulated": True,
                "node_id": "card_boundary",
            }

            svc = pipefy_service.PipefyService()
            response = svc.process_card_updated(request)

        assert response.prioridade == "prioridade_alta"