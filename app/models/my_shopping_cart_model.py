from pydantic import BaseModel
from datetime import datetime

class ProductCart(BaseModel):
    id: str
    username: str
    user_id: str
    product_name: str
    product_id: str
    product_price: int
    quantity: int
    product_added_to_cart: datetime