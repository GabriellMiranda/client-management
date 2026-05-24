from common.db import get_connection
from common.exceptions import InternalServerError
from models import CreateClienteRequest

STATUS_AGUARDANDO_ANALISE = "Aguardando Análise"
CONTACT_TYPE_EMAIL = "EMAIL"
STATUS_TYPE_CODE = "AGUARDANDO_ANALISE"


class PersonRepository:
    def create_cliente(self, request: CreateClienteRequest) -> tuple[int, str]:
        try:
            with get_connection() as conn:
                with conn.transaction():
                    with conn.cursor() as cur:

                        person_id = self._insert_person(cur, request)
                        self._insert_email_contact(cur, person_id, str(request.cliente_email))
                        self._insert_initial_status(cur, person_id)

            return person_id, STATUS_AGUARDANDO_ANALISE

        except Exception as error:
            raise InternalServerError(
                detail=f"Falha ao persistir cliente: {error}"
            ) from error

    def _insert_person(self, cur, request: CreateClienteRequest) -> int:
        cur.execute(
            """
            INSERT INTO person (name, request_type, net_worth, person_type_id)
            VALUES (
                %s,
                %s,
                %s,
                (SELECT id FROM person_type WHERE code = %s AND deleted_at IS NULL)
            )
            RETURNING id
            """,
            (
                request.cliente_nome,
                request.tipo_solicitacao,
                request.valor_patrimonio,
                "CLIENTE",
            ),
        )

        row = cur.fetchone()
        return row[0]

    def _insert_email_contact(self, cur, person_id: int, email: str) -> None:
        cur.execute(
            """
            INSERT INTO contact (person_id, contact_type_id, value)
            SELECT %s, ct.id, %s
            FROM contact_type ct
            WHERE ct.code = %s AND ct.deleted_at IS NULL
            """,
            (person_id, email, CONTACT_TYPE_EMAIL),
        )

    def _insert_initial_status(self, cur, person_id: int) -> None:
        cur.execute(
            """
            INSERT INTO person_status (person_id, person_status_type_id)
            SELECT %s, pst.id
            FROM person_status_type pst
            WHERE pst.code = %s AND pst.deleted_at IS NULL
            """,
            (person_id, STATUS_TYPE_CODE),
        )
