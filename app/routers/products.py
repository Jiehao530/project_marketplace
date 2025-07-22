import os
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__) + "/../"))
from fastapi import APIRouter, HTTPException, status, Depends, Form
from models.product_model import ProductInput, ProductFinal
from models.user_model import UserFinal
from helpers.users_helper import verify_token
from bson import ObjectId
from datetime import datetime
from services.database import product_collection
from helpers.products_helper import search_products, existing_product
from schemes.product_scheme import product_scheme
from helpers.my_shopping_cart_helper import add_to_cart

router = APIRouter()

@router.post("/product/upload", status_code=status.HTTP_201_CREATED)
async def upload_product(data: ProductInput, user: UserFinal = Depends(verify_token)):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="You must log in to upload a product")
    
    data_dict = dict(data)
    data_dict["supplier"] = user.username
    data_dict["supplier_id"] = ObjectId(user.id)
    data_dict["upload_date"] = datetime.utcnow()

    new_product = await product_collection.insert_one(data_dict)
    id = new_product.inserted_id

    search = await search_products("_id", ObjectId(id))
    return ProductFinal(**product_scheme(search))

@router.get("/product/{name}", status_code=status.HTTP_202_ACCEPTED)
async def get_product(name: str):
    search = await search_products("name", name)
    if search is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="The product was not found")
    return search

@router.post("/product/{name}/add-to-cart", status_code=status.HTTP_202_ACCEPTED)
async def add_product_to_cart(name: str, quantity: int = Form(...), user: UserFinal = Depends(verify_token)):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="You must log in to buy the product")
    
    product = await existing_product(name) 
    if product.quantity == 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Out of stock")
    elif product.quantity < quantity:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"There isn't enough stock of the product. Only {product.quantity} left.")
    
    await add_to_cart(user, product, quantity)
    return {"detail": "The product has been successfully added to the shopping cart"}
