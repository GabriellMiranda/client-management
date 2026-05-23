from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class CreateClienteResponse(BaseModel):
    id: UUID
    cliente_nome: str
    cliente_email: EmailStr
    tipo_solicitacao: str
    valor_patrimonio: int
    status: str = Field(default="Aguardando Análise")
