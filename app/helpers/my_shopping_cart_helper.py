import os
import sys
sys.path.insert(os.path.abspath(os.path.dirname(__file__) + "/../"))
from services.database import my_shopping_cart_collection
from models.product_model import ProductFinal
from models.user_model import UserFinal
from bson import ObjectId
from fastapi import HTTPException, status
from datetime import datetime

async def add_to_cart(user: UserFinal, product: ProductFinal, quantity: int):
    data_product = {
        "username": user.username,
        "user_id": ObjectId(user.id),
        "product_name": product.name,
        "product_id": ObjectId(product.id),
        "quantity": quantity,
        "product_added_to_cart": datetime.utcnow()
    }

    product_added = await my_shopping_cart_collection.insert_one(data_product)
    if product_added is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Error adding the product to the shopping cart")
