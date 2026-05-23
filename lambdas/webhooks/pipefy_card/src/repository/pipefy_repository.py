from common.db import get_connection
from common.exceptions import InternalServerError, NotFound

STATUS_PROCESSADO = "Processado"
STATUS_TYPE_CODE_PROCESSADO = "PROCESSADO"
CONTACT_TYPE_EMAIL = "EMAIL"
PRIORIDADE_ALTA = "prioridade_alta"
PRIORIDADE_NORMAL = "prioridade_normal"
PATRIMONIO_LIMITE = 200000


class PipefyRepository:
    def get_person_by_email(self, email: str) -> dict:
        """Busca pessoa por e-mail."""
        try:
            with get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        SELECT p.id, p.name, p.net_worth, p.priority
                        FROM person p
                        INNER JOIN contact c ON c.person_id = p.id
                        INNER JOIN contact_type ct ON ct.id = c.contact_type_id
                        WHERE c.value = %s 
                        AND ct.code = %s 
                        AND p.deleted_at IS NULL
                        AND c.deleted_at IS NULL
                        AND ct.deleted_at IS NULL
                        LIMIT 1
                        """,
                        (email, CONTACT_TYPE_EMAIL),
                    )
                    row = cur.fetchone()
                    if not row:
                        raise NotFound(detail="Cliente não encontrado")
                    return {
                        "id": row[0],
                        "name": row[1],
                        "net_worth": float(row[2]),
                        "priority": row[3],
                    }
        except NotFound:
            raise
        except Exception as error:
            raise InternalServerError(
                detail=f"Falha ao buscar cliente: {error}"
            ) from error

    def event_already_processed(self, event_id: str) -> bool:
        """Verifica se o evento já foi processado (idempotência)."""
        try:
            with get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        SELECT id FROM webhook_event
                        WHERE event_id = %s AND deleted_at IS NULL
                        LIMIT 1
                        """,
                        (event_id,),
                    )
                    row = cur.fetchone()
                    return row is not None
        except Exception as error:
            raise InternalServerError(
                detail=f"Falha ao verificar evento: {error}"
            ) from error

    def register_event(self, event_id: str) -> None:
        """Registra o evento como processado."""
        try:
            with get_connection() as conn:
                with conn.transaction():
                    with conn.cursor() as cur:
                        cur.execute(
                            """
                            INSERT INTO webhook_event (event_id)
                            VALUES (%s)
                            """,
                            (event_id,),
                        )
        except Exception as error:
            raise InternalServerError(
                detail=f"Falha ao registrar evento: {error}"
            ) from error

    def update_person_status_and_priority(
        self, person_id: int, priority: str
    ) -> None:
        """Atualiza status para Processado e define prioridade."""
        try:
            with get_connection() as conn:
                with conn.transaction():
                    with conn.cursor() as cur:
                        # Atualiza prioridade na tabela person
                        cur.execute(
                            """
                            UPDATE person
                            SET priority = %s, modified_at = CURRENT_TIMESTAMP
                            WHERE id = %s AND deleted_at IS NULL
                            """,
                            (priority, person_id),
                        )

                        # Insere novo status
                        cur.execute(
                            """
                            INSERT INTO person_status (person_id, person_status_type_id)
                            SELECT %s, pst.id
                            FROM person_status_type pst
                            WHERE pst.code = %s AND pst.deleted_at IS NULL
                            """,
                            (person_id, STATUS_TYPE_CODE_PROCESSADO),
                        )
        except Exception as error:
            raise InternalServerError(
                detail=f"Falha ao atualizar cliente: {error}"
            ) from error

    def calculate_priority(self, net_worth: float) -> str:
        """Calcula prioridade baseada no patrimônio."""
        return PRIORIDADE_ALTA if net_worth >= PATRIMONIO_LIMITE else PRIORIDADE_NORMAL
