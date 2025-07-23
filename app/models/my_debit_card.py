from pydantic import BaseModel
from datetime import datetime

class DebitCard(BaseModel):
    id: str
    holder: str
    holder_id: str
    serial_number: int
    pin: int
    balance : float
    created_date: datetime