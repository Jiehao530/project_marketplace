from pydantic import BaseModel
from datetime import datetime

class ProductInput(BaseModel):
    name: str
    description: str
    price: float
    quantity: int
    category: str

class ProductFinal(ProductInput):
    id: str
    supplier: str
    supplier_id : str
    upload_date: datetime