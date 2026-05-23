from pydantic import BaseModel


class CardUpdatedResponse(BaseModel):
    message: str
    event_id: str
    cliente_email: str
    prioridade: str
    status: str
