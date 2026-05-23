from pydantic import BaseModel, EmailStr, Field


class CardUpdatedRequest(BaseModel):
    event_id: str = Field(..., min_length=1, description="ID único do evento para idempotência")
    card_id: str = Field(..., min_length=1, description="ID do card no Pipefy")
    cliente_email: EmailStr = Field(..., description="E-mail do cliente")
    timestamp: str = Field(..., min_length=1, description="Timestamp do evento")
