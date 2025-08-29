import os
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__) + "/../"))
from services.database import my_shopping_cart_collection
from models.product_model import ProductFinal
from models.user_model import UserFinal
from bson import ObjectId
from fastapi import HTTPException, status
from datetime import datetime
from models.my_shopping_cart_model import ProductCart
from schemes.my_shopping_cart_scheme import my_shopping_cart_scheme, my_shopping_cart_schemes

async def add_to_cart(user: UserFinal, product: ProductFinal, quantity: int):
    data_product = {
        "username": user.username,
        "user_id": ObjectId(user.id),
        "product_name": product.name,
        "product_id": ObjectId(product.id),
        "product_price": product.price,
        "quantity": quantity,
        "product_added_to_cart": datetime.utcnow()
    }

    product_added = await my_shopping_cart_collection.insert_one(data_product)
    if product_added is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Error adding the product to the shopping cart")

async def search_products_cart(field: str, value):
    search = await my_shopping_cart_collection.find_one({field: value})
    if search:
        return ProductCart(**my_shopping_cart_scheme(search))
    else: 
        return None

async def get_total_price_of_products(user_id):
    total_price = 0
    products_list = await my_shopping_cart_collection.find({"user_id": ObjectId(user_id)}).to_list()

    for product in products_list:
        price = product["product_price"] * product["quantity"]
        total_price += price

    return total_price
