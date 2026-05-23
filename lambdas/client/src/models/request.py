from pydantic import BaseModel, EmailStr, Field


class CreateClienteRequest(BaseModel):
    cliente_nome: str = Field(..., min_length=1, description="Nome completo do cliente")
    cliente_email: EmailStr = Field(..., description="E-mail válido do cliente")
    tipo_solicitacao: str = Field(..., min_length=1, description="Tipo da solicitação cadastral")
    valor_patrimonio: int = Field(..., ge=0, description="Valor do patrimônio em reais")
