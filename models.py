from pydantic import BaseModel


class TicketResponse(BaseModel):
    category: str
    priority: str
    sentiment: str
    team: str

class TicketRequest(BaseModel):
    message: str